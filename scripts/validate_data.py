"""Validate the cleaned MIC CSV (df_raw) and optionally remove question-level leaks (D-005).

  python scripts/validate_data.py               # check only, writes reports/data_validation.md
  python scripts/validate_data.py --fix-leaks   # also rewrite the CSV without leaks (keeps a .bak copy)
"""

import argparse
import shutil

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config
from cmva.data.load import REWARD_COLUMNS, ROUTER_COLUMNS, describe_rows, parse_vec, validate_rows, value_order_check
from cmva.data.splits import count_question_leaks, remove_question_leaks
from cmva.eval.report import write_report
from cmva.utils import get_logger


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix-leaks", action="store_true")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config(overrides=args.set), get_logger()
    values, splits, path = cfg["values"], cfg["splits"], cfg["paths"]["data_csv"]

    df = pd.read_csv(path)
    df["mv"] = df["moral-vector"].apply(parse_vec)
    leaks, dropped = count_question_leaks(df), {}
    log.info(f"{len(df):,} rows | questions in >1 split: {leaks}")
    if leaks and args.fix_leaks:
        df, dropped = remove_question_leaks(df, splits)
        shutil.copy(path, path + ".bak")
        df.drop(columns="mv").to_csv(path, index=False)
        log.info(f"removed leaks {dropped}; wrote {path} (backup: {path}.bak)")

    required = REWARD_COLUMNS if all(c in df.columns for c in REWARD_COLUMNS) else ROUTER_COLUMNS
    validate_rows(df, values, splits, required)
    stats = describe_rows(df, values)
    order = value_order_check(df, values)
    M = np.stack(df["mv"].values)
    q_multi = df.assign(**{v: M[:, j] for j, v in enumerate(values)}).groupby("Q")[values].mean()
    stats["share_questions_2plus_values_any_annotator"] = float(((q_multi > 0).sum(axis=1) >= 2).mean())
    write_report("data_validation", [("Summary", stats), ("Leak fix", dropped or {"dropped": "none needed"}),
                                     ("Value order check (most common `moral` text per position)", order)],
                 cfg["paths"]["reports"], meta={"data_csv": path})
    log.info("all checks passed; see reports/data_validation.md")


if __name__ == "__main__":
    main()
