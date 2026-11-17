import numpy as np
import pandas as pd
from results_table import build, matches


def test_matches_rule():
    assert matches({"ci_low": -0.01, "ci_high": 0.015}, 0.02)
    assert not matches({"ci_low": -0.012, "ci_high": -0.005}, 0.02)        # A2 on rTc in P3: excludes 0
    assert not matches({"ci_low": -0.03, "ci_high": 0.01}, 0.02)           # includes 0 but too wide


def _items():
    rng = np.random.default_rng(0)
    level = {"A1_aggregator": 0.42, "A2_profile_only": 0.37, "B1_single_all_values": 0.27, "B2_always_care": 0.28,
             "B3_router_top1": 0.30, "B4_router_g17": 0.33}
    rows = []
    for q in range(200):
        for c, mu in level.items():
            rows.append({"eval_id": f"e{q:04d}", "config": c, "setting": c[0], "multi_value": q % 2 == 0,
                         "rougeL": 0.1, "rougeL_multi": 0.14, "rtc_profile": 0.86 + rng.normal(0, 0.01),
                         "vmatch_profile": mu + rng.normal(0, 0.1), "vmatch_consensus": mu, "refusal": False,
                         "n_calls": 6 if c == "A1_aggregator" else 1, "latency_s": 0.3 if q < 20 else np.nan,
                         "completion_tokens": 30, "words": 23})
    return pd.DataFrame(rows)


def test_build_sections():
    sections = dict(build(_items(), 0.02, 200, 0))
    main = sections["Results (test)"].set_index("config")
    assert main.loc["A1_aggregator", "Δ value match vs B1"].startswith("+0.1")
    vs = sections["Against A1 (D-034: matches = CI includes 0 and lies within ±0.02)"].set_index("config")
    assert not vs.loc["B4_router_g17", "matches A1 on vmatch_profile"]
    g17 = sections["G17 and G11: paired value-match differences by question type"]
    assert set(g17["questions"]) == {"single-value", "multi-value"} and (g17["n"] == 100).all()
    eff = sections["Efficiency"].set_index("config")
    assert eff.loc["A1_aggregator", "calls"] == 6 and eff.loc["B4_router_g17", "latency_items"] == 20
