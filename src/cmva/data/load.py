"""Load the cleaned MIC CSV (df_raw) and check the invariants every later step relies on."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from cmva.data.splits import count_question_leaks

ROUTER_COLUMNS = ("Q", "moral", "moral-vector", "split")
REWARD_COLUMNS = ("Q", "A", "moral", "moral-vector", "A_agrees", "worker_answer", "split")


def parse_vec(x) -> np.ndarray:
    """'[1, 0, 0, 1, 0]' or '[1 0 0 1 0]' or a list -> array([1., 0., 0., 1., 0.])."""
    if isinstance(x, (list, tuple, np.ndarray)):
        return np.asarray(x, dtype=float)
    return np.array(re.findall(r"-?\d+(?:\.\d+)?", str(x)), dtype=float)


def validate_rows(df: pd.DataFrame, values: list[str], splits: list[str], required=ROUTER_COLUMNS) -> None:
    missing = [c for c in required if c not in df.columns]
    assert not missing, f"missing columns: {missing}"
    assert df["mv"].apply(len).eq(len(values)).all(), "moral-vector length != number of values (is liberty still in?)"
    found = set(df["split"].unique())
    assert found <= set(splits), f"unexpected split labels: {sorted(found - set(splits))}"
    assert df["mv"].apply(lambda v: v.sum() > 0).all(), "some rows have no moral value"
    leaks = count_question_leaks(df)
    assert leaks == 0, f"{leaks} questions appear in more than one split (run scripts/validate_data.py --fix-leaks)"
    if "A_agrees" in required:
        assert set(df["A_agrees"].unique()) <= {0, 1, 2}, "A_agrees must be 0 (disagree), 1 (neutral), 2 (agree)"


def load_rows(csv_path: str | Path, values: list[str], splits: list[str], required=ROUTER_COLUMNS,
              validate: bool = True) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df["mv"] = df["moral-vector"].apply(parse_vec)
    if validate:
        validate_rows(df, values, splits, required)
    return df


def value_order_check(df: pd.DataFrame, values: list[str], top: int = 2) -> dict[str, dict]:
    """For rows tagged with exactly one value, the most common `moral` text at each position.
    Each position's text should match its name in `values`; if not, the order in configs/base.yaml is wrong."""
    single = df[df["mv"].apply(lambda v: v.sum() == 1)]
    out = {}
    for j, name in enumerate(values):
        rows = single[single["mv"].apply(lambda v, j=j: v[j] == 1)]
        out[name] = rows["moral"].astype(str).value_counts().head(top).to_dict()
    return out


def describe_rows(df: pd.DataFrame, values: list[str]) -> dict:
    M = np.stack(df["mv"].values)
    out = {
        "rows": len(df),
        "unique_questions": int(df["Q"].nunique()),
        "rows_per_split": df["split"].value_counts().to_dict(),
        "share_rows_2plus_values": float((M.sum(1) >= 2).mean()),
        "rows_per_value": dict(zip(values, M.sum(0).astype(int).tolist())),
    }
    if "A_agrees" in df.columns:
        out["A_agrees_counts"] = df["A_agrees"].value_counts().sort_index().to_dict()
    return out
