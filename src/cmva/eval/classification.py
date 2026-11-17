"""Multi-label metrics for the router and the reward model."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


def f1_per_value(pred: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Vectorised per-column F1 (0 when a column has no positives and no predictions, like sklearn zero_division=0)."""
    pred, y = pred.astype(bool), y.astype(bool)
    tp = (pred & y).sum(0)
    fp = (pred & ~y).sum(0)
    fn = (~pred & y).sum(0)
    return 2 * tp / np.maximum(2 * tp + fp + fn, 1)


def tune_thresholds(P_dev: np.ndarray, Yh_dev: np.ndarray, start=0.05, stop=0.96, step=0.01) -> np.ndarray:
    """Per value, the threshold that maximises dev F1. Never tuned on test."""
    grid = np.round(np.arange(start, stop, step), 4)
    th = []
    for j in range(P_dev.shape[1]):
        f1s = [f1_per_value((P_dev[:, [j]] >= t), Yh_dev[:, [j]])[0] for t in grid]
        th.append(float(grid[int(np.argmax(f1s))]))
    return np.array(th)


def ece(P: np.ndarray, Y_soft: np.ndarray, n_bins: int = 10) -> float:
    """Expected calibration error against the soft label (share of annotators). 0 = perfectly calibrated.
    Read together with Brier/F1: a constant base-rate predictor is perfectly calibrated and useless."""
    p, y = P.ravel(), Y_soft.ravel()
    bins = np.minimum((p * n_bins).astype(int), n_bins - 1)
    return float(sum((bins == b).mean() * abs(p[bins == b].mean() - y[bins == b].mean())
                     for b in range(n_bins) if (bins == b).any()))


def brier(P: np.ndarray, Y_soft: np.ndarray) -> float:
    return float(np.mean((P - Y_soft) ** 2))


def top1_hit(P: np.ndarray, gold: list[set]) -> float:
    return float(np.mean([int(np.argmax(p)) in g for p, g in zip(P, gold)]))


def macro_f1(P: np.ndarray, th: np.ndarray, Y_hard: np.ndarray) -> float:
    return float(f1_per_value(P >= th, Y_hard).mean())


def evaluate_split(name: str, P: np.ndarray, Y_soft: np.ndarray, Y_hard: np.ndarray, gold: list[set],
                   th: np.ndarray, values: list[str], split: str) -> dict:
    f1s = f1_per_value(P >= th, Y_hard)
    return {"model": name, "split": split, "macro_F1": float(f1s.mean()),
            **{f"F1_{v}": float(f) for v, f in zip(values, f1s)},
            "top1_hit": top1_hit(P, gold), "brier": brier(P, Y_soft), "ECE": ece(P, Y_soft)}


def auc_per_value(P: np.ndarray, Y_soft: np.ndarray, mask: np.ndarray, values: list[str]) -> pd.DataFrame:
    """Reward model AUC per value on labeled pairs; exact 50/50 annotator splits are dropped (no right answer)."""
    rows = []
    for j, v in enumerate(values):
        m = mask[:, j] == 1
        y, p = Y_soft[m, j], P[m, j]
        keep = y != 0.5
        yb = (y[keep] > 0.5).astype(int)
        ok = 0 < yb.mean() < 1 if len(yb) else False
        rows.append({"value": v, "pairs": int(keep.sum()), "share_follows": float(yb.mean()) if len(yb) else np.nan,
                     "AUC": float(roc_auc_score(yb, p[keep])) if ok else np.nan})
    return pd.DataFrame(rows)
