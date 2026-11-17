"""Hand check of generations (P3 step 6): draw a seeded sample stratified by config, then summarise annotations.

  python scripts/hand_check.py sample --items artifacts/eval/p3_baselines_items.csv --n 30
      -> artifacts/eval/p3_baselines_handcheck.csv (text stays local; fill in the human_* columns)
  python scripts/hand_check.py summarise --sheet artifacts/eval/p3_baselines_handcheck.csv
      -> reports/p3_baselines_handcheck.md (numbers only, no generated text)

Annotation columns (0/1): human_ok = a sensible answer to the question; human_fits_values = expresses the profile's
values; human_refusal, human_degenerate. The summary compares them with the judges: do answers I call fine score
higher on rᵀc / value match than answers I call bad?
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.eval.report import write_report
from cmva.utils import get_logger

HUMAN = ["human_ok", "human_fits_values", "human_refusal", "human_degenerate"]


def sample(items: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    """About n/k items per config (k configs), same seed -> same sample."""
    configs = sorted(items["config"].unique())
    per = [n // len(configs) + (1 if i < n % len(configs) else 0) for i in range(len(configs))]
    parts = [items[items["config"] == c].sample(k, random_state=seed) for c, k in zip(configs, per)]
    keep = ["eval_id", "config", "Q", "response", "reference", *[c for c in items.columns if c.startswith("c_")],
            "routed_values", "refusal", "ai_deflection", "words", "rtc_profile", "vmatch_profile"]
    out = pd.concat(parts)[[c for c in keep if c in items.columns]].reset_index(drop=True)
    for h in HUMAN:
        out[h] = ""
    out["note"] = ""
    return out


def summarise(sheet: pd.DataFrame) -> list:
    s = sheet.copy()
    for h in HUMAN:
        s[h] = pd.to_numeric(s[h], errors="coerce")
    assert s[HUMAN].notna().all().all(), "every human_* cell must be 0 or 1"
    by_config = s.groupby("config")[HUMAN].mean().reset_index()
    agree = []
    for h, metric in (("human_ok", "rtc_profile"), ("human_fits_values", "vmatch_profile"), ("human_ok", "vmatch_profile")):
        g = s.groupby(h)[metric].mean()
        agree.append({"human_label": h, "judge_metric": metric, "mean_if_1": g.get(1, np.nan), "mean_if_0": g.get(0, np.nan),
                      "n_1": int((s[h] == 1).sum()), "n_0": int((s[h] == 0).sum())})
    regex = {"refusal: regex vs human, agreement": float((s["refusal"].astype(bool) == s["human_refusal"].astype(bool)).mean())}
    return [("Human labels by config (share of sampled answers)", by_config),
            ("Do the judges agree with the human labels? (mean judge score by human label)", pd.DataFrame(agree)),
            ("Refusal detector check", regex)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["sample", "summarise"])
    ap.add_argument("--items", help="per-item CSV written by scripts/evaluate.py generation")
    ap.add_argument("--sheet", help="annotated hand-check CSV")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", overrides=args.set), get_logger()
    if args.mode == "sample":
        out = Path(args.items).with_name(Path(args.items).name.replace("_items.csv", "_handcheck.csv"))
        assert not out.exists(), f"{out} exists; annotations would be overwritten"
        sample(pd.read_csv(args.items), args.n, cfg["seed"]).to_csv(out, index=False)
        log.info(f"sample: {out}")
    else:
        sheet = pd.read_csv(args.sheet)
        name = Path(args.sheet).stem
        path = write_report(name, summarise(sheet), resolve(cfg["paths"]["reports"]), {"sheet": args.sheet, "n": len(sheet)})
        log.info(f"report: {path}")


if __name__ == "__main__":
    main()
