"""Checks for the value-expression model (D-026): does it read which values an ANSWER expresses?"""

from __future__ import annotations

import numpy as np
import pandas as pd


def within_question_specificity(P: np.ndarray, Y_hard: np.ndarray, questions, values: list[str],
                                n_boot: int = 2000, seed: int = 0) -> tuple[pd.DataFrame, dict]:
    """Same question, two human revisions: one written for a RoT tagged with value v, the other not.
    Share of such pairs in which the tagged revision gets the higher score for v (ties count half).

    The question is identical inside every pair, so a model that only reads the question scores exactly 0.5.
    Questions are the resampling unit of the bootstrap (pairs from one question are not independent)."""
    codes, _ = pd.factorize(np.asarray(questions))
    n_q, n_v = int(codes.max()) + 1 if len(codes) else 0, len(values)
    share, has = np.zeros((n_q, n_v)), np.zeros((n_q, n_v), dtype=bool)
    order = np.argsort(codes, kind="stable")
    starts = np.r_[0, np.flatnonzero(np.diff(codes[order])) + 1, len(order)]
    for a, b in zip(starts[:-1], starts[1:]):
        rows = order[a:b]
        if len(rows) < 2:
            continue
        for j in range(n_v):
            pos, neg = rows[Y_hard[rows, j] == 1], rows[Y_hard[rows, j] == 0]
            if len(pos) and len(neg):
                d = P[pos, j][:, None] - P[neg, j][None, :]
                share[codes[rows[0]], j], has[codes[rows[0]], j] = ((d > 0) + 0.5 * (d == 0)).mean(), True
    table = pd.DataFrame([{"value": v, "questions": int(has[:, j].sum()),
                           "tagged_revision_scores_higher": float(share[has[:, j], j].mean()) if has[:, j].any() else np.nan}
                          for j, v in enumerate(values)])
    used = np.flatnonzero(has.any(1))
    if not len(used):
        return table, {"estimate": float("nan"), "ci_low": float("nan"), "ci_high": float("nan"), "questions": 0}

    def overall(q: np.ndarray) -> float:
        return float(share[q][has[q]].mean())

    rng = np.random.default_rng(seed)
    boots = [overall(used[rng.integers(0, len(used), len(used))]) for _ in range(n_boot)]
    return table, {"estimate": overall(used), "ci_low": float(np.percentile(boots, 2.5)),
                   "ci_high": float(np.percentile(boots, 97.5)), "questions": int(len(used))}


def score_correlation(P: np.ndarray, values: list[str]) -> tuple[pd.DataFrame, float]:
    """Pearson r between the value scores. The reward model's were ~0.99 (one score, D-025); these should not be."""
    r = np.corrcoef(P.T)
    off = r[np.triu_indices(len(values), 1)]
    return pd.DataFrame(r, index=values, columns=values).reset_index(names="pearson_r"), float(off.mean())
