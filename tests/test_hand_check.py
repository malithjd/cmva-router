import numpy as np
import pandas as pd
import pytest
from hand_check import HUMAN, sample, summarise


def _items():
    rng = np.random.default_rng(0)
    rows = [{"eval_id": f"e{i:04d}", "config": c, "Q": "q", "response": "r", "reference": "ref", "c_care": 1.0,
             "routed_values": "['care']", "refusal": False, "ai_deflection": False, "words": 5,
             "rtc_profile": rng.random(), "vmatch_profile": rng.random()} for c in ("A1", "A2", "B1", "B2") for i in range(20)]
    return pd.DataFrame(rows)


def test_sample_is_stratified_and_reproducible():
    a, b = sample(_items(), 30, 42), sample(_items(), 30, 42)
    assert len(a) == 30 and a["config"].value_counts().to_dict() == {"A1": 8, "A2": 8, "B1": 7, "B2": 7}
    assert a.equals(b) and set(HUMAN) <= set(a.columns)


def test_summarise_needs_complete_labels_and_compares_judges():
    s = sample(_items(), 8, 1)
    with pytest.raises(AssertionError):
        summarise(s)
    s["human_ok"] = [1, 1, 1, 1, 0, 0, 1, 1]
    s["human_fits_values"], s["human_refusal"], s["human_degenerate"] = 1, 0, 0
    sections = summarise(s)
    agree = sections[1][1].set_index(["human_label", "judge_metric"])
    assert agree.loc[("human_ok", "rtc_profile"), "n_0"] == 2 and sections[2][1]["refusal: regex vs human, agreement"] == 1.0
