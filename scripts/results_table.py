"""P4 results table (docs/EVAL.md §G): every config vs B1, vs A1 (with the D-034 "matches" verdict) and vs B2,
the single- vs multi-value breakdown that tests G17, and the efficiency columns.

  python scripts/results_table.py --items artifacts/eval/p4_test_items.csv [--items more.csv ...] --name p4_results

Each --items file is a per-item CSV written by scripts/evaluate.py generation. All must come from the same eval set;
an (eval_id, config) pair may appear only once across them.
"""

import argparse

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config
from cmva.eval.report import write_report
from cmva.eval.stats import mean_diff_ci
from cmva.utils import get_logger

ORDER = ["B0_no_values", "A1_aggregator", "A2_profile_only", "A3_router_profile_g17", "B1_single_all_values", "B2_always_care",
         "B3_router_top1", "B4_router_g17", "B5_router_g17_rag"]
METRICS = ("rtc_profile", "vmatch_profile")


def paired(items: pd.DataFrame, a: str, b: str, metric: str, n_boot: int, seed: int, mask=None) -> dict | None:
    t = items.pivot_table(index="eval_id", columns="config", values=metric)
    if a not in t.columns or b not in t.columns:
        return None
    if mask is not None:
        t = t[t.index.isin(mask)]
    t = t[[a, b]].dropna()
    return mean_diff_ci(t[a].values, t[b].values, n_boot=n_boot, seed=seed) | {"n": len(t)}


def matches(res: dict, margin: float) -> bool:
    """D-034: CI of (config - A1) includes 0 and lies within +-margin."""
    return res["ci_low"] <= 0 <= res["ci_high"] and -margin <= res["ci_low"] and res["ci_high"] <= margin


def fmt(res: dict | None) -> str:
    return "" if res is None else f"{res['estimate']:+.3f} [{res['ci_low']:+.3f}, {res['ci_high']:+.3f}]"


def build(items: pd.DataFrame, margin: float, n_boot: int, seed: int) -> list:
    configs = [c for c in ORDER if c in set(items["config"])]
    g = items.groupby("config")
    main, eff, vs_a1 = [], [], []
    for c in configs:
        x = g.get_group(c)
        main.append({"setting": x["setting"].iloc[0] if "setting" in x else "", "config": c, "n": len(x),
                     "rougeL": x["rougeL"].mean(), "rougeL_multi": x["rougeL_multi"].mean(),
                     "rtc": x["rtc_profile"].mean(), "Δ rtc vs B1": fmt(paired(items, c, "B1_single_all_values", "rtc_profile", n_boot, seed)),
                     "value_match": x["vmatch_profile"].mean(), "value_match_consensus": x["vmatch_consensus"].mean(),
                     "Δ value match vs B1": fmt(paired(items, c, "B1_single_all_values", "vmatch_profile", n_boot, seed)),
                     "Δ value match vs B2": fmt(paired(items, c, "B2_always_care", "vmatch_profile", n_boot, seed)),
                     "refusal": x["refusal"].mean()})
        eff.append({"config": c, "calls": x["n_calls"].mean(), "latency_p50": x["latency_s"].quantile(0.5),
                    "latency_p95": x["latency_s"].quantile(0.95), "latency_items": int(x["latency_s"].notna().sum()),
                    "completion_tokens_per_item": x["completion_tokens"].mean(), "words_mean": x["words"].mean()})
        if c != "A1_aggregator":
            row = {"config": c}
            for m in METRICS:
                r = paired(items, c, "A1_aggregator", m, n_boot, seed)
                if r is not None:
                    row[f"{m} − A1"] = fmt(r)
                    row[f"matches A1 on {m}"] = matches(r, margin)
            vs_a1.append(row)
    multi = set(items.loc[items["multi_value"].astype(bool), "eval_id"])
    single = set(items["eval_id"]) - multi
    g17 = []
    for a, b in (("B4_router_g17", "B3_router_top1"), ("B4_router_g17", "B1_single_all_values"),
                 ("B4_router_g17", "B2_always_care"), ("A3_router_profile_g17", "A2_profile_only"),
                 ("B5_router_g17_rag", "B4_router_g17")):
        for label, mask in (("single-value", single), ("multi-value", multi)):
            r = paired(items, a, b, "vmatch_profile", n_boot, seed, mask)
            if r is not None:
                g17.append({"comparison": f"{a} − {b}", "questions": label, "n": r["n"], "value match diff [95% CI]": fmt(r),
                            "excludes_0": r["excludes_0"]})
    by_type = (items.assign(type=np.where(items["multi_value"].astype(bool), "multi", "single"))
               .pivot_table(index="config", columns="type", values="vmatch_profile").reindex(configs).reset_index())
    return [("Results (test)", pd.DataFrame(main)),
            (f"Against A1 (D-034: matches = CI includes 0 and lies within ±{margin})", pd.DataFrame(vs_a1)),
            ("G17 and G11: paired value-match differences by question type", pd.DataFrame(g17)),
            ("Value match by question type", by_type),
            ("Efficiency", pd.DataFrame(eff))]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", action="append", required=True)
    ap.add_argument("--name", default="p4_results")
    ap.add_argument("--margin", type=float, default=0.02)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", overrides=args.set), get_logger()
    items = pd.concat([pd.read_csv(p) for p in args.items], ignore_index=True)
    dup = items.duplicated(["eval_id", "config"]).sum()
    assert dup == 0, f"{dup} (eval_id, config) pairs appear in more than one --items file"
    path = write_report(args.name, build(items, args.margin, cfg["eval"]["n_bootstrap"], cfg["seed"]), cfg["paths"]["reports"],
                        {"items": ", ".join(args.items), "margin": args.margin})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
