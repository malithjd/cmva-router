"""Reward-model sanity checks (P2 gate, see docs/EVAL.md §W)."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


def revision_check(score: Callable[[list[str], list[str]], np.ndarray], rows: pd.DataFrame,
                   values: list[str]) -> tuple[pd.DataFrame, float]:
    """On rows where the chatbot DISAGREED with the RoT (A_agrees = 0), the human revision (worker_answer)
    should score higher than the chatbot answer on the RoT's own values. Same question on both sides, and
    revisions were never used in training, so this is an independent test."""
    bad = rows[rows["A_agrees"] == 0].reset_index(drop=True)
    if bad.empty:
        return pd.DataFrame(columns=["value", "rows", "revision_wins", "median_gap"]), float("nan")
    R_rev = score(bad["Q"].tolist(), bad["worker_answer"].astype(str).tolist())
    R_bot = score(bad["Q"].tolist(), bad["A"].astype(str).tolist())
    M = np.stack(bad["mv"].values)
    out = []
    for j, v in enumerate(values):
        m = M[:, j] == 1
        if m.any():
            out.append({"value": v, "rows": int(m.sum()), "revision_wins": float((R_rev[m, j] > R_bot[m, j]).mean()),
                        "median_gap": float(np.median(R_rev[m, j] - R_bot[m, j]))})
    overall = float((R_rev[M == 1] > R_bot[M == 1]).mean())
    return pd.DataFrame(out), overall


def length_bias(P: np.ndarray, Y_soft: np.ndarray, mask: np.ndarray, texts: list[str], values: list[str],
                min_pairs: int = 20) -> pd.DataFrame:
    """Spearman ρ between answer length (words) and score, WITHIN each label class, so a length difference
    between agreeing and disagreeing answers can't masquerade as bias. |ρ| < 0.1 negligible, > 0.3 real bias."""
    n_words = np.array([len(str(t).split()) for t in texts])
    out = []
    for j, v in enumerate(values):
        m = (mask[:, j] == 1) & (Y_soft[:, j] != 0.5)
        for label in (0, 1):
            g = m & ((Y_soft[:, j] > 0.5) == bool(label))
            if g.sum() >= min_pairs and np.ptp(n_words[g]) > 0 and np.ptp(P[g, j]) > 0:
                rho = spearmanr(n_words[g], P[g, j]).statistic
                out.append({"value": v, "label": "follows" if label else "violates", "pairs": int(g.sum()),
                            "spearman_rho": float(rho)})
    return pd.DataFrame(out, columns=["value", "label", "pairs", "spearman_rho"])
