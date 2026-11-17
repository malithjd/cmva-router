"""The generator pilot's selection rule (D-031) on hand-made tables."""

import numpy as np
import pandas as pd
from pilot_select import choose_version, exclusions, per_run_table

PC = {"max_refusal": 0.10, "max_over_words": 0.20, "max_empty": 0.01, "max_thinking": 0.0}


def _items(refusal_v0, refusal_v1, vm_v0, vm_v1, n=100):
    rows = []
    for version, ref, vm in (("v0", refusal_v0, vm_v0), ("v1", refusal_v1, vm_v1)):
        k = int(ref * n)
        rows += [{"version": version, "refusal": i < k, "vmatch_profile": vm, "rtc_profile": 0.8} for i in range(n)]
    return pd.DataFrame(rows)


def test_v1_wins_only_if_it_refuses_less_without_losing_value_match():
    assert choose_version(_items(0.20, 0.05, 0.50, 0.49), ["v0", "v1"], 0.02)[0] == "v1"
    assert choose_version(_items(0.20, 0.05, 0.50, 0.45), ["v0", "v1"], 0.02)[0] == "v0"    # loses 0.05 value match
    assert choose_version(_items(0.05, 0.05, 0.50, 0.60), ["v0", "v1"], 0.02)[0] == "v0"    # does not refuse less


def test_per_run_table():
    items = pd.DataFrame({"run": ["a"] * 4, "version": ["v0"] * 4, "config": ["B1", "B1", "B4", "B4"], "generator": "m",
                          "refusal": [True, False, False, False], "ai_deflection": False, "words": [0, 40, 10, 12],
                          "thinking": False, "vmatch_profile": [0.1, 0.3, 0.5, 0.7], "rtc_profile": 0.8,
                          "rougeL_multi": 0.2, "latency_s": [0.1, None, 0.3, 0.5]})
    t = per_run_table(items, 30).set_index("config")
    assert t.loc["B1", "over_30_words"] == 0.5 and t.loc["B1", "empty"] == 0.5 and t.loc["B1", "refusal"] == 0.5
    assert t.loc["B4", "vmatch_profile"] == 0.6 and t.loc["B4", "latency_p50"] == 0.4 and t.loc["B1", "n"] == 2


def test_exclusions_by_limit_and_missing_run():
    table = pd.DataFrame([
        {"run": "a", "version": "v1", "config": "B1", "n": 50, "refusal": 0.04, "over_30_words": 0.1, "empty": 0.0, "thinking": 0.0},
        {"run": "a", "version": "v1", "config": "B4", "n": 50, "refusal": 0.06, "over_30_words": 0.1, "empty": 0.0, "thinking": 0.0},
        {"run": "b", "version": "v1", "config": "B1", "n": 50, "refusal": 0.30, "over_30_words": 0.1, "empty": 0.0, "thinking": 0.0},
        {"run": "b", "version": "v1", "config": "B4", "n": 50, "refusal": 0.10, "over_30_words": 0.5, "empty": 0.0, "thinking": 0.02},
    ])
    out = exclusions(table, ["a", "b", "c"], "v1", PC, 30)
    assert "a" not in out and out["c"] == "did not run"
    assert "refusal 0.20" in out["b"] and "over_30_words" in out["b"] and "thinking" in out["b"]
    assert np.isclose(0.05, (table[table.run == "a"].refusal * 0.5).sum())    # pooled with item weights
