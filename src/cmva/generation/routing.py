"""Which values go into the prompt, and with what weight, for each configuration (docs/PLAN.md P3 table).

c = moral profile of the eval item (Setting A only), p = the router's calibrated scores for the question.
"""

from __future__ import annotations

import numpy as np

from cmva.router.policies import select

SETTING = {"B0_no_values": "B", "A1_aggregator": "A", "A2_profile_only": "A", "A3_router_profile_g17": "A", "B1_single_all_values": "B",
           "B2_always_care": "B", "B3_router_top1": "B", "B4_router_g17": "B", "B5_router_g17_rag": "B"}
# Steerability probe (D-053): the same question answered once per forced single-value profile.
# F_<v> = one call with only value v; A1F_<v> = the 6-call aggregator given the one-hot profile v.
STEER_VALUES = ("care", "fairness", "loyalty", "authority", "sanctity")
SETTING.update({f"F_{v}": "S" for v in STEER_VALUES})
SETTING.update({f"A1F_{v}": "S" for v in STEER_VALUES})


def forced_value(config: str) -> str | None:
    """The value a steerability-probe config forces (F_care -> care, A1F_care -> care), else None."""
    for prefix in ("F_", "A1F_"):
        if config.startswith(prefix) and config[len(prefix):] in STEER_VALUES:
            return config[len(prefix):]
    return None


def _normalized(values: list[str], idx: list[int], w: np.ndarray) -> dict[str, float]:
    total = float(sum(w[j] for j in idx))
    return {values[j]: (float(w[j]) / total if total > 0 else 1.0 / len(idx)) for j in idx}


def routed_weights(config: str, values: list[str], c: np.ndarray, p: np.ndarray, thresholds, k_max: int = 3) -> dict[str, float]:
    """Value -> weight (sums to 1) for a single-call config. A1 has no routed set: its agents cover all values."""
    c, p = np.asarray(c, dtype=float), np.asarray(p, dtype=float)
    n = len(values)
    if config == "A2_profile_only":
        return _normalized(values, [j for j in range(n) if c[j] > 0], c)
    if config == "A3_router_profile_g17":
        support = {j for j in range(n) if c[j] > 0}
        chosen = sorted(select(p, policy="threshold", th=np.asarray(thresholds), k_max=k_max)[0] & support)
        chosen = chosen or [int(np.argmax(p * c))]
        return _normalized(values, chosen, p * c)
    if config.startswith("F_") and forced_value(config):
        return {forced_value(config): 1.0}
    if config == "B0_no_values":
        return {}
    if config == "B1_single_all_values":
        return {v: 1.0 / n for v in values}
    if config == "B2_always_care":
        return {"care": 1.0}
    if config == "B3_router_top1":
        return {values[int(np.argmax(p))]: 1.0}
    if config in ("B4_router_g17", "B5_router_g17_rag"):
        return _normalized(values, sorted(select(p, policy="threshold", th=np.asarray(thresholds), k_max=k_max)[0]), p)
    raise ValueError(f"no routed weights for config {config!r}")
