"""P4 robustness (D-037): the test job ran twice; a conclusion is robust only if it holds in both runs.

  python scripts/robustness.py --runs a b      # reads reports/p4_results_{a,b}.json -> reports/p4_robustness.md
  python scripts/robustness.py --prefix p7_results --name p7_robustness
"""

import argparse
import json
import re
from pathlib import Path

import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.eval.report import write_report
from cmva.utils import get_logger

CI = re.compile(r"([+-]\d+\.\d+) \[([+-]\d+\.\d+), ([+-]\d+\.\d+)\]")


def verdict(cell: str) -> str:
    """'+0.012 [+0.003, +0.020]' -> 'higher' / 'lower' / 'no difference'."""
    m = CI.fullmatch(str(cell).strip())
    if not m:
        return ""
    lo, hi = float(m.group(2)), float(m.group(3))
    return "higher" if lo > 0 else ("lower" if hi < 0 else "no difference")


def claims(report: dict) -> dict[str, tuple[str, str]]:
    """claim -> (estimate with CI, verdict) for every comparison in a p4_results report."""
    s, out = report["sections"], {}
    for r in s["Results (test)"]:
        for col in ("Δ rtc vs B1", "Δ value match vs B1", "Δ value match vs B2"):
            if r["config"] not in col and r.get(col):
                out[f"{r['config']}: {col}"] = (r[col], verdict(r[col]))
    a1 = next((v for k, v in s.items() if k.startswith("Against A1")), [])
    for r in a1:
        for m in ("rtc_profile", "vmatch_profile"):
            if f"{m} − A1" in r:
                out[f"{r['config']} − A1 on {m}"] = (r[f"{m} − A1"], f"matches A1: {r[f'matches A1 on {m}']}")
    for r in s.get("G17 and G11: paired value-match differences by question type", []):
        cell = r["value match diff [95% CI]"]
        out[f"{r['comparison']} ({r['questions']})"] = (cell, verdict(cell))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs=2, default=["a", "b"])
    ap.add_argument("--prefix", default="p4_results", help="reports/<prefix>_<run>.json")
    ap.add_argument("--name", default="p4_robustness")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", overrides=args.set), get_logger()
    rep = resolve(cfg["paths"]["reports"])
    c = [claims(json.loads(Path(rep / f"{args.prefix}_{r}.json").read_text())) for r in args.runs]
    rows = [{"claim": k, f"run {args.runs[0]}": c[0][k][0], f"run {args.runs[1]}": c[1].get(k, ("", ""))[0],
             "verdict a": c[0][k][1], "verdict b": c[1].get(k, ("", ""))[1],
             "robust": c[0][k][1] == c[1].get(k, ("", ""))[1]} for k in c[0]]
    table = pd.DataFrame(rows)
    summary = {"claims": len(table), "same verdict in both runs": int(table["robust"].sum()),
               "differ": table.loc[~table["robust"], "claim"].tolist() or "none"}
    path = write_report(args.name, [("Summary", summary), ("Every claim, both runs", table)], rep,
                        {"runs": " vs ".join(args.runs), "rule": "D-037"})
    log.info(f"{summary} | report: {path}")


if __name__ == "__main__":
    main()
