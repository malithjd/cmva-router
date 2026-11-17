"""Frozen generation eval sets (D-016).

One row per unique question of the chosen split (test = final eval, dev = tuning). Each question gets one randomly chosen RoT row as its moral
profile c (Setting A input, and the rᵀc weights for every config), that row's worker_answer as the
single reference, and all of the question's worker_answers as multi-references.
A floor of `min_per_value` questions per value keeps rare values (sanctity) measurable.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from cmva.data.labels import gold_sets


def build_eval_set(df: pd.DataFrame, values: list[str], n: int = 1500, min_per_value: int = 150,
                   seed: int = 42, split: str = "test") -> pd.DataFrame:
    """split="test" -> the frozen final eval set; split="dev" -> the tuning set for G12/G11 (never tune on test)."""
    rng = np.random.default_rng(seed)
    part = df[df["split"] == split].reset_index(drop=True)
    rows = []
    for q, grp in part.groupby("Q", sort=True):
        pick = grp.iloc[int(rng.integers(len(grp)))]
        soft = np.mean(np.stack(grp["mv"].values), axis=0)
        refs = list(dict.fromkeys(grp["worker_answer"].astype(str).tolist()))
        rows.append({"Q": q, "reference": str(pick["worker_answer"]), "references": json.dumps(refs),
                     "n_rows": len(grp), **{f"c_{v}": float(x) for v, x in zip(values, pick["mv"])},
                     **{f"q_{v}": float(x) for v, x in zip(values, soft)}})
    pool = pd.DataFrame(rows)
    n = min(n, len(pool))

    C = pool[[f"c_{v}" for v in values]].values
    chosen: list[int] = []
    taken = np.zeros(len(pool), dtype=bool)
    for j in np.argsort(C.sum(0)):                       # rarest value first
        have = int(C[chosen, j].sum()) if chosen else 0
        candidates = np.where((C[:, j] == 1) & ~taken)[0]
        need = min(max(min_per_value - have, 0), len(candidates), n - len(chosen))
        if need > 0:
            pick = rng.choice(candidates, size=need, replace=False)
            chosen.extend(pick.tolist())
            taken[pick] = True
    rest = np.where(~taken)[0]
    fill = rng.choice(rest, size=n - len(chosen), replace=False) if n > len(chosen) else []
    chosen.extend(list(fill))

    out = pool.iloc[chosen].sample(frac=1.0, random_state=seed).reset_index(drop=True)
    Q_soft = out[[f"q_{v}" for v in values]].values
    out["multi_value"] = [len(g) >= 2 for g in gold_sets(Q_soft)]
    out.insert(0, "eval_id", [f"{'d' if split == 'dev' else 'e'}{i:04d}" for i in range(len(out))])
    return out


def file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_eval_set(path: str | Path, values: list[str], expected_sha256: str | None = None) -> pd.DataFrame:
    if expected_sha256:
        actual = file_sha256(path)
        assert actual == expected_sha256, (
            f"eval set changed: sha256 {actual[:12]}… != frozen {expected_sha256[:12]}…. "
            "The eval set is frozen; rebuild only with a DECISIONS.md entry.")
    ev = pd.read_csv(path)
    ev["references"] = ev["references"].apply(json.loads)
    missing = [c for c in ["eval_id", "Q", "reference", *[f"c_{v}" for v in values]] if c not in ev.columns]
    assert not missing, f"eval set missing columns: {missing}"
    return ev
