"""k-policies: how many values to route to (G17, D-011).

top1 / top2   fixed k
threshold     every value above its own calibrated threshold (1..k_max)   <- chosen on dev in P1
entropy       spread of the 5 scores decides k: confident -> 1, unsure -> 2 or k_max
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def select(P: np.ndarray, policy: str, th=None, h=(0.5, 0.8), k_max: int = 3) -> list[set[int]]:
    out = []
    for p in np.atleast_2d(P):
        order = np.argsort(-p)
        if policy == "threshold":
            S = [int(j) for j in order if p[j] >= th[j]][:k_max]
            out.append(set(S) if S else {int(order[0])})
            continue
        if policy == "top1":
            k = 1
        elif policy == "top2":
            k = 2
        elif policy == "entropy":
            q = p / p.sum()
            H = -(q * np.log(q + 1e-12)).sum() / np.log(len(p))
            k = 1 if H < h[0] else (2 if H < h[1] else k_max)
        else:
            raise ValueError(f"unknown policy {policy!r}")
        out.append({int(j) for j in order[:k]})
    return out


def set_f1(S: set, G: set) -> float:
    tp = len(S & G)
    return 0.0 if tp == 0 else 2 * tp / (len(S) + len(G))


def per_item_set_f1(P: np.ndarray, gold: list[set], **policy) -> np.ndarray:
    return np.array([set_f1(s, g) for s, g in zip(select(P, **policy), gold)])


def score_policy(P: np.ndarray, gold: list[set], **policy) -> dict:
    S = select(P, **policy)
    f = np.array([set_f1(s, g) for s, g in zip(S, gold)])
    multi = np.array([len(g) >= 2 for g in gold])
    return {"set_F1": f.mean(),
            "set_F1_single": f[~multi].mean() if (~multi).any() else np.nan,
            "set_F1_multi": f[multi].mean() if multi.any() else np.nan,
            "avg_k": float(np.mean([len(s) for s in S]))}


def tune_entropy_cutoffs(P_dev: np.ndarray, gold_dev: list[set], h1=(0.20, 0.95, 0.05), h2=(0.25, 1.00, 0.05),
                         k_max: int = 3) -> tuple[float, float]:
    grid = [(round(a, 2), round(b, 2)) for a in np.arange(*h1) for b in np.arange(*h2) if b > a]
    return max(grid, key=lambda h: score_policy(P_dev, gold_dev, policy="entropy", h=h, k_max=k_max)["set_F1"])


def make_policies(thresholds, entropy_cutoffs, k_max: int = 3) -> dict[str, dict]:
    return {"top-1": {"policy": "top1"},
            "top-2": {"policy": "top2"},
            "threshold": {"policy": "threshold", "th": np.asarray(thresholds), "k_max": k_max},
            "entropy": {"policy": "entropy", "h": tuple(entropy_cutoffs), "k_max": k_max}}


def policy_table(P: np.ndarray, gold: list[set], idx: dict, policies: dict, splits=("dev", "test")) -> pd.DataFrame:
    rows = []
    for s in splits:
        g = [gold[k] for k in idx[s]]
        for name, kw in policies.items():
            rows.append({"policy": name, "split": s, **score_policy(P[idx[s]], g, **kw)})
    return pd.DataFrame(rows)


def best_policy(table: pd.DataFrame, split: str = "dev", metric: str = "set_F1") -> str:
    return str(table[table["split"] == split].set_index("policy")[metric].idxmax())
