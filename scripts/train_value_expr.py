"""Phase 2b — train and evaluate the value-expression model (D-026): which values does an answer express?

Trained on human revisions: one row per (Q, worker_answer), label = the values of the RoT that revision was
written to follow. Input is the answer alone (`value_expr.input=answer`) or the (question, answer) pair.

  python scripts/train_value_expr.py
  python scripts/train_value_expr.py --set value_expr.input=pair
"""

import argparse
import datetime as dt

from transformers import AutoTokenizer

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.labels import build_revision_table
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.eval.suites import value_expr_suite
from cmva.training import EncoderConfig, auto_max_len, make_loader, predict_logits, train_encoder
from cmva.utils import get_logger, get_runtime, save_json, set_seed, sigmoid


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("value_expr", "eval", overrides=args.set), get_logger()
    vc, values, seed = cfg["value_expr"], cfg["values"], cfg["seed"]
    mode = vc["input"]
    assert mode in ("answer", "pair"), f"value_expr.input must be answer or pair, got {mode!r}"
    name = f"{vc['out_prefix']}_{mode}"
    set_seed(seed)
    out = resolve(cfg["paths"]["artifacts"]) / name
    out.mkdir(parents=True, exist_ok=True)

    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    rv = build_revision_table(df, values, cfg["splits"])
    log.info(f"{len(rv.rv):,} (Q, revision) rows | " + str({s: len(i) for s, i in rv.idx.items()}) +
             " | share tagged: " + str(dict(zip(values, rv.Y_hard.mean(0).round(3)))))

    rt = get_runtime(cfg["runtime"]["mixed_precision"])
    ec = EncoderConfig.from_dict(vc)
    log.info(f"runtime: {rt.describe()} | model: {ec.model_name} | input: {mode}")
    tok = AutoTokenizer.from_pretrained(ec.model_name)
    Q, A = rv.rv["Q"].tolist(), rv.rv["answer"].tolist()

    def texts(idx):
        """(texts_a, texts_b) for the tokenizer: the answer alone, or the (question, answer) pair."""
        return ([A[i] for i in idx], None) if mode == "answer" else ([Q[i] for i in idx], [A[i] for i in idx])

    a, b = texts(rv.idx["train"])
    max_len = auto_max_len(tok, a, b, cap=ec.max_len_cap, seed=seed) if ec.max_len == "auto" else int(ec.max_len)
    log.info(f"max_len = {max_len}")
    dl = {}
    for s in ("train", "dev", "test"):
        a, b = texts(rv.idx[s])
        dl[s] = make_loader(tok, a, rv.Y_soft[rv.idx[s]], None, max_len, ec.batch_size, shuffle=(s == "train"),
                            texts_b=b, seed=seed)
    model, hist, best_epoch = train_encoder(ec, len(values), dl["train"], dl["dev"], rv.Y_soft[rv.idx["dev"]], None,
                                            rt, log.info)
    P = {s: sigmoid(predict_logits(model, dl[s], rt)) for s in ("dev", "test")}

    config = {"values": values, "model_name": ec.model_name, "max_len": max_len, "input": mode, "best_epoch": best_epoch,
              "trained_on": "human revisions (worker_answer); label = values of the RoT the revision follows",
              "seed": seed, "trained": dt.date.today().isoformat()}
    model.save_pretrained(out / "model")
    tok.save_pretrained(out / "model")
    save_json(config, out / "value_expr_config.json")
    hist.to_csv(out / "history.csv", index=False)
    for s in ("dev", "test"):
        frame = rv.rv.iloc[rv.idx[s]][["Q", "answer"]].copy()
        frame[[f"e_{v}" for v in values]] = P[s]
        frame.to_csv(out / f"revision_preds_{s}.csv", index=False)

    sections, verdict = value_expr_suite(rv, P, values, cfg["eval"]["value_expr_gates"], cfg["eval"]["n_bootstrap"], seed)
    meta = {"seed": seed, "model": ec.model_name, "input": mode, "best_epoch": best_epoch, "max_len": max_len,
            "runtime": rt.describe(), "rows": len(rv.rv)}
    path = write_report(name, sections + [("Training history", hist)], cfg["paths"]["reports"], meta)
    log.info(f"gates: {verdict}")
    log.info(f"report: {path} | artifacts: {out}")
    log.info("Record the gate outcome in docs/DECISIONS.md (D-026 follow-up) with these numbers.")


if __name__ == "__main__":
    main()
