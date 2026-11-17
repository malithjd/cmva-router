"""Phase 2 — train and evaluate the value reward model (was notebooks/02_reward_models.ipynb). Design: D-014.

Trains on chatbot answers only (A_agrees 2 = follows, 0 = violates; neutral dropped), one row per (Q, A),
masked soft-label BCE. Human revisions (worker_answer) are held out as an independent check.

  python scripts/train_reward.py
  python scripts/train_reward.py --set reward.epochs=3
"""

import argparse
import datetime as dt

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.labels import build_pair_table
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.eval.suites import reward_suite
from cmva.reward.scorer import RewardModel, profile_score
from cmva.training import EncoderConfig, auto_max_len, make_loader, predict_logits, train_encoder
from cmva.utils import get_logger, get_runtime, save_json, set_seed, sigmoid


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("reward", "eval", overrides=args.set), get_logger()
    wc, values, seed = cfg["reward"], cfg["values"], cfg["seed"]
    set_seed(seed)
    out = resolve(cfg["paths"]["artifacts"]) / wc["out_subdir"]
    out.mkdir(parents=True, exist_ok=True)

    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    pt = build_pair_table(df, values, cfg["splits"])
    labeled = pt.mask.sum(0)
    log.info(f"{len(pt.qa):,} (Q, A) pairs | " + str({s: len(i) for s, i in pt.idx.items()}) +
             " | share follows: " + str(dict(zip(values, ((pt.Y_soft * pt.mask).sum(0) / np.maximum(labeled, 1)).round(3)))))

    rt = get_runtime(cfg["runtime"]["mixed_precision"])
    ec = EncoderConfig.from_dict(wc)
    log.info(f"runtime: {rt.describe()} | model: {ec.model_name}")
    tok = AutoTokenizer.from_pretrained(ec.model_name)
    Q, A = pt.qa["Q"].tolist(), pt.qa["A"].tolist()
    tr = pt.idx["train"]
    max_len = auto_max_len(tok, [Q[i] for i in tr], [A[i] for i in tr], cap=ec.max_len_cap, seed=seed) \
        if ec.max_len == "auto" else int(ec.max_len)
    log.info(f"max_len = {max_len}")
    dl = {s: make_loader(tok, [Q[i] for i in pt.idx[s]], pt.Y_soft[pt.idx[s]], pt.mask[pt.idx[s]], max_len,
                         ec.batch_size, shuffle=(s == "train"), texts_b=[A[i] for i in pt.idx[s]], seed=seed)
          for s in ("train", "dev", "test")}
    model, hist, best_epoch = train_encoder(ec, len(values), dl["train"], dl["dev"], pt.Y_soft[pt.idx["dev"]],
                                            pt.mask[pt.idx["dev"]], rt, log.info)
    P_test = sigmoid(predict_logits(model, dl["test"], rt))

    reward_config = {"values": values, "model_name": ec.model_name, "max_len": max_len, "best_epoch": best_epoch,
                     "trained_on": "chatbot answers, A_agrees 2 (follows) vs 0 (violates); neutral dropped",
                     "seed": seed, "trained": dt.date.today().isoformat()}
    model.save_pretrained(out / "model")
    tok.save_pretrained(out / "model")
    save_json(reward_config, out / "reward_config.json")
    hist.to_csv(out / "history.csv", index=False)
    test_frame = pt.qa.iloc[pt.idx["test"]][["Q", "A"]].copy()
    test_frame[[f"p_{v}" for v in values]] = P_test
    test_frame.to_csv(out / "pair_preds_test.csv", index=False)

    scorer = RewardModel(model, tok, reward_config, rt)
    sections, verdict = reward_suite(pt, P_test, df[df["split"] == "test"], scorer.score, values, cfg["eval"]["reward_gates"])
    demo = wc["demo"]
    R = scorer.score([demo["question"]] * len(demo["answers"]), demo["answers"])
    rtc = profile_score(R, np.tile(demo["profile"], (len(R), 1)))
    demo_df = pd.DataFrame([{"answer": a, **{v: round(float(x), 2) for v, x in zip(values, r)}, "rtc": round(float(s), 2)}
                            for a, r, s in zip(demo["answers"], R, rtc)])
    meta = {"seed": seed, "model": ec.model_name, "best_epoch": best_epoch, "max_len": max_len, "runtime": rt.describe(),
            "pairs": len(pt.qa)}
    path = write_report("reward", sections + [("Demo", demo_df), ("Training history", hist)], cfg["paths"]["reports"], meta)
    log.info(f"gates: {verdict}")
    log.info(f"report: {path} | artifacts: {out}")
    log.info("Record the gate outcome in docs/DECISIONS.md (D-014 follow-up) with these numbers.")


if __name__ == "__main__":
    main()
