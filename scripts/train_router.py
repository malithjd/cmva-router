"""Phase 1 — train and evaluate the moral-value router (was notebooks/01_router.ipynb).

Prior and TF-IDF baselines -> DeBERTa fine-tune (soft-label BCE, early stopping) -> per-value temperature
scaling on dev -> thresholds on dev -> k-policy (G17) chosen on dev -> save -> suite R report.

  python scripts/train_router.py                              # full run (GPU)
  python scripts/train_router.py --baselines-only             # prior + TF-IDF only (CPU, minutes)
  python scripts/train_router.py --set router.epochs=4 seed=13
"""

import argparse
import datetime as dt

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.labels import build_question_table
from cmva.data.load import ROUTER_COLUMNS, load_rows
from cmva.eval.classification import tune_thresholds
from cmva.eval.report import write_report
from cmva.eval.suites import router_suite
from cmva.router.baselines import fit_tfidf_lr, prior_probs
from cmva.router.calibration import fit_temperature
from cmva.router.policies import best_policy, make_policies, policy_table, select, tune_entropy_cutoffs
from cmva.training import EncoderConfig, auto_max_len, make_loader, predict_logits, train_encoder
from cmva.utils import get_logger, get_runtime, save_json, set_seed, sigmoid


def augment_rows(qt, path) -> tuple[list[str], np.ndarray]:
    """Paraphrases (columns Q, Q_genz, ok) of TRAIN questions, each labelled with its original's soft label."""
    aug = pd.read_csv(path)
    aug = aug[aug["ok"].astype(bool) & (aug["split"] == "train")]
    pos = {q: i for i, q in enumerate(qt.qdf["Q"])}
    rows = [pos[q] for q in aug["Q"]]
    assert all(qt.qdf["split"].iloc[i] == "train" for i in rows), "augmentation must use train questions only"
    return aug["Q_genz"].tolist(), qt.Y_soft[rows]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baselines-only", action="store_true")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("router", "eval", overrides=args.set), get_logger()
    rc, values, seed = cfg["router"], cfg["values"], cfg["seed"]
    set_seed(seed)
    out = resolve(cfg["paths"]["artifacts"]) / rc["out_subdir"]
    out.mkdir(parents=True, exist_ok=True)

    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], ROUTER_COLUMNS)
    qt = build_question_table(df, values, cfg["splits"])
    log.info(f"{len(df):,} rows -> {len(qt.qdf):,} questions | " + str({s: len(i) for s, i in qt.idx.items()}))
    texts = qt.qdf["Q"].tolist()

    preds = {"prior": prior_probs(qt.Y_soft[qt.idx["train"]], len(texts))}
    tf = fit_tfidf_lr(texts, qt.idx, qt.Y_soft, rc["tfidf"]["C_grid"], rc["tfidf"]["ngram_range"],
                      rc["tfidf"]["min_df"], rc["tfidf"]["max_features"])
    preds["tfidf_lr"] = tf.P
    log.info(f"TF-IDF best C={tf.C} | dev soft-BCE by C: {tf.dev_losses}")
    extra = [("TF-IDF top words per value", pd.DataFrame(tf.top_words(values)))]
    meta = {"seed": seed, "data_csv": cfg["paths"]["data_csv"], "questions": len(texts)}
    router_config = None

    if not args.baselines_only:
        rt = get_runtime(cfg["runtime"]["mixed_precision"])
        ec = EncoderConfig.from_dict(rc)
        log.info(f"runtime: {rt.describe()} | model: {ec.model_name}")
        tok = AutoTokenizer.from_pretrained(ec.model_name)
        train_q = [texts[i] for i in qt.idx["train"]]
        max_len = auto_max_len(tok, train_q, cap=ec.max_len_cap, seed=seed) if ec.max_len == "auto" else int(ec.max_len)
        log.info(f"max_len = {max_len}")
        dl = {s: make_loader(tok, [texts[i] for i in qt.idx[s]], qt.Y_soft[qt.idx[s]], None, max_len,
                             ec.batch_size, shuffle=(s == "train"), seed=seed) for s in ("train", "dev", "test")}
        if rc.get("augment_csv"):                     # P5: extra training texts with their originals' labels (D-040)
            aug_q, aug_y = augment_rows(qt, resolve(rc["augment_csv"]))
            dl["train"] = make_loader(tok, train_q + aug_q, np.concatenate([qt.Y_soft[qt.idx["train"]], aug_y]), None, max_len,
                                      ec.batch_size, shuffle=True, seed=seed)
            log.info(f"augmented training: {len(train_q):,} + {len(aug_q):,} paraphrases")
            meta["augmented_with"] = f"{len(aug_q)} paraphrases ({rc['augment_csv']})"
        model, hist, best_epoch = train_encoder(ec, len(values), dl["train"], dl["dev"], qt.Y_soft[qt.idx["dev"]],
                                                None, rt, log.info)
        L = np.full_like(qt.Y_soft, np.nan)
        for s in ("dev", "test"):
            L[qt.idx[s]] = predict_logits(model, dl[s], rt)
        T = fit_temperature(L[qt.idx["dev"]], qt.Y_soft[qt.idx["dev"]])
        preds["deberta"], preds["deberta+temp"] = sigmoid(L), sigmoid(L / T)
        log.info("temperature per value: " + str(dict(zip(values, T.round(3)))))

        P_cal, dev = preds["deberta+temp"], qt.idx["dev"]
        th = tune_thresholds(P_cal[dev], qt.Y_hard[dev])
        h = tune_entropy_cutoffs(P_cal[dev], [qt.gold[k] for k in dev], rc["entropy_grid"]["h1"],
                                 rc["entropy_grid"]["h2"], rc["k_max"])
        pol_table = policy_table(P_cal, qt.gold, qt.idx, make_policies(th, h, rc["k_max"]))
        chosen = best_policy(pol_table, "dev")
        router_config = {"values": values, "model_name": ec.model_name, "max_len": max_len, "temperature": T.tolist(),
                         "thresholds": th.tolist(), "entropy_cutoffs": list(h), "k_policy": chosen, "k_max": rc["k_max"],
                         "best_epoch": best_epoch, "seed": seed, "trained": dt.date.today().isoformat()}
        model.save_pretrained(out / "model")
        tok.save_pretrained(out / "model")
        save_json(router_config, out / "router_config.json")
        hist.to_csv(out / "history.csv", index=False)

        pols = make_policies(th, h, rc["k_max"])
        for s in ("dev", "test"):
            i = qt.idx[s]
            sel = select(P_cal[i], **pols[chosen])
            frame = qt.qdf.iloc[i][["Q", "split", "n_rows", *values]].rename(columns={v: f"gold_{v}" for v in values})
            frame[[f"p_{v}" for v in values]] = P_cal[i]
            frame["routed"] = ["|".join(values[j] for j in sorted(S, key=lambda j: -p[j])) for S, p in zip(sel, P_cal[i])]
            frame.to_csv(out / f"router_preds_{s}.csv", index=False)

        demo = rc.get("demo_questions") or []
        if demo:
            Pd = sigmoid(predict_logits(model, make_loader(tok, demo, np.zeros((len(demo), len(values))), None,
                                                           max_len, 64, False), rt) / T)
            extra.append(("Demo routing", pd.DataFrame(
                [{"question": q, **{v: round(float(x), 2) for v, x in zip(values, p)},
                  "routed": ", ".join(values[j] for j in sorted(S, key=lambda j: -p[j]))}
                 for q, p, S in zip(demo, Pd, select(Pd, **pols[chosen]))])))
        extra.append(("Training history", hist))
        meta.update({"model": ec.model_name, "best_epoch": best_epoch, "max_len": max_len, "runtime": rt.describe()})

    np.savez_compressed(out / "predictions.npz", questions=np.array(texts, dtype=str), **preds)
    name = rc.get("report_name", "router")
    sections, summary = router_suite(qt, preds, values, router_config, resolve(cfg["paths"]["reports"]) / f"{name}_calibration.png",
                                     cfg["eval"]["n_bootstrap"], seed)
    path = write_report(name, sections + extra, cfg["paths"]["reports"], meta)
    log.info(f"report: {path} | artifacts: {out}")
    log.info("If this run changes the pipeline or its numbers, add an entry to docs/DECISIONS.md.")


if __name__ == "__main__":
    main()
