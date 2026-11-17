"""G12: prompt version inheritance, weights display, and the acceptance rule (D-035)."""

import numpy as np
import pandas as pd
import pytest
from g12_select import clustered_diff_ci, decide

from cmva.config import load_config
from cmva.generation.prompts import PromptSet, compose_system_prompt, resolve_version

RULE = {"max_refusal": 0.02, "rouge_tolerance": 0.005, "max_over_words": 0.20}


def test_versions_inherit_from_their_base():
    versions = {"v0": {"single": "s", "values": {"care": "C0", "fairness": "F0"}, "style": "x"},
                "a": {"base": "v0", "style": "y", "values": {"care": "C1"}},
                "b": {"base": "a", "show_weights": True}}
    b = resolve_version(versions, "b")
    assert b["style"] == "y" and b["values"] == {"care": "C1", "fairness": "F0"} and b["show_weights"] and b["single"] == "s"
    with pytest.raises(AssertionError, match="cycle"):
        resolve_version({"x": {"base": "y"}, "y": {"base": "x"}}, "x")


def test_g12_candidates_load_and_change_only_what_they_target():
    cfg = load_config("prompts", overrides=["prompts.versions.g12_r2a.base=g12_r1a", "prompts.versions.g12_r3b.base=g12_r2a"])
    v0, r1a = PromptSet.from_config(cfg, "v0"), PromptSet.from_config(cfg, "g12_r1a")
    assert r1a.values == v0.values and r1a.style != v0.style
    r2a = PromptSet.from_config(cfg, "g12_r2a")
    assert r2a.style == r1a.style and r2a.values["care"].startswith("Care: notice")
    r3b = PromptSet.from_config(cfg, "g12_r3b")
    text = compose_system_prompt({"care": 0.7, "loyalty": 0.3}, r3b)
    assert "(70%)" in text and "(30%)" in text and "(70%)" not in compose_system_prompt({"care": 0.7, "loyalty": 0.3}, r2a)


def _items(version, vm, n_q=60, refusal=0.0, rouge=0.14, words=20):
    rng = np.random.default_rng(len(version))
    rows = []
    for q in range(n_q):
        for c in ("A2", "B1", "B4"):
            rows.append({"version": version, "eval_id": f"d{q:04d}", "config": c, "vmatch_profile": vm + rng.normal(0, 0.05),
                         "rtc_profile": 0.86, "rougeL_multi": rouge, "refusal": rng.random() < refusal,
                         "ai_deflection": False, "words": words})
    return pd.DataFrame(rows)


def test_candidate_wins_only_with_a_detectable_gain_and_passing_guards():
    items = pd.concat([_items("v0", 0.30), _items("a", 0.36), _items("b", 0.40, refusal=0.2)])
    table, d = decide(items, ["v0", "a", "b"], RULE, 30, 300, 0)
    assert d["winner"] == "a"                                  # b is better but refuses too often
    assert not table.set_index("candidate").loc["b", "guard_refusal"]
    _, d = decide(pd.concat([_items("v0", 0.30), _items("a", 0.301)]), ["v0", "a"], RULE, 30, 300, 0)
    assert d["winner"] == "v0" and "CI includes 0" in d["why"]
    _, d = decide(pd.concat([_items("v0", 0.30), _items("a", 0.36, rouge=0.12)]), ["v0", "a"], RULE, 30, 300, 0)
    assert d["winner"] == "v0" and d["why"] == "no candidate passed the guards"


def test_clustered_ci_pairs_by_question_and_config():
    inc, cand = _items("v0", 0.3), _items("a", 0.3)
    cand["vmatch_profile"] = inc["vmatch_profile"].values + 0.05
    r = clustered_diff_ci(cand, inc, "vmatch_profile", 200, 0)
    assert r["estimate"] == pytest.approx(0.05) and r["pairs"] == 180 and r["excludes_0"]
