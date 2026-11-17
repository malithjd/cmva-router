"""Reliability diagram: predicted probability vs share of annotators tagging the value."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


def reliability_plot(curves: dict[str, np.ndarray], Y_soft: np.ndarray, path: str | Path, n_bins: int = 10,
                     title: str = "Router calibration (test)") -> Path:
    plt.figure(figsize=(5, 5))
    plt.plot([0, 1], [0, 1], "k--", label="perfect")
    y = Y_soft.ravel()
    for label, P in curves.items():
        p = P.ravel()
        bins = np.minimum((p * n_bins).astype(int), n_bins - 1)
        keep = [b for b in range(n_bins) if (bins == b).any()]
        plt.plot([p[bins == b].mean() for b in keep], [y[bins == b].mean() for b in keep], "o-", label=label)
    plt.xlabel("predicted probability")
    plt.ylabel("share of annotators tagging the value")
    plt.title(title)
    plt.legend()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    return path
