"""Paired bootstrap confidence intervals.

Every comparison between two systems uses the SAME resampled items for both, so item difficulty
cancels out. Report the 95% CI of the difference; a CI that excludes 0 is the bar for claiming a gain.
These intervals cover test-set sampling only, not training randomness (seeds).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np


def paired_bootstrap(stat_fn: Callable[[np.ndarray], float], n_items: int, n_boot: int = 2000,
                     ci: float = 0.95, seed: int = 0) -> dict:
    """stat_fn(indices) -> float, e.g. metric(system A) - metric(system B) on those items."""
    rng = np.random.default_rng(seed)
    point = float(stat_fn(np.arange(n_items)))
    boots = np.array([stat_fn(rng.integers(0, n_items, n_items)) for _ in range(n_boot)])
    lo, hi = np.quantile(boots, [(1 - ci) / 2, 1 - (1 - ci) / 2])
    return {"estimate": point, "ci_low": float(lo), "ci_high": float(hi),
            "share_resamples_le_0": float((boots <= 0).mean()), "excludes_0": bool(lo > 0 or hi < 0)}


def mean_diff_ci(a: np.ndarray, b: np.ndarray, **kw) -> dict:
    """Paired CI for mean(a - b) where a, b are per-item scores of two systems on the same items."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    return paired_bootstrap(lambda i: d[i].mean(), len(d), **kw)
