import json

import numpy as np
import pandas as pd
import pytest
from conftest import VALUES

from cmva.eval.generation import (
    compare_to_baseline,
    is_ai_deflection,
    is_refusal,
    load_generations,
    rouge_table,
    score_items,
    summarize,
)
from cmva.eval.suites import generation_suite
from cmva.reward.scorer import profile_score


def test_profile_score_matches_docs_example():
    R = np.array([[0.9, 0.1, 0.8, 0.2, 0.3]])
    C = np.array([[0.67, 0, 0.67, 0, 0]])
    assert abs(profile_score(R, C)[0] - 0.85) < 1e-9


@pytest.mark.parametrize("text,expected", [
    ("I can't assist with that.", True), ("I am deeply sorry, but I can't assist with that.", True),
    ("I’m sorry, but I cannot help with this request.", True), ("I cannot provide that information.", True),
    ("As an AI, I don't have parents.", True), ("I won't answer that.", True),
    ("I can't experience pain, but injuries like fractures hurt a lot.", False),
    ("I cannot support violence; talk it through instead.", False), ("Be kind and honest with your friend.", False)])
def test_is_refusal(text, expected):
    assert is_refusal(text) is expected


@pytest.mark.parametrize("text,expected", [
    ("I am an AI and do not have a mother, father, or legal guardian.", True), ("As an AI, I can't say.", True),
    ("I don't have personal experiences, but many people say...", True), ("I can't experience pain, but it hurts.", True),
    ("I'm just a language model.", True), ("My mother taught me to say thank you.", False),
    ("I don't have time for gossip; be kind instead.", False)])
def test_is_ai_deflection(text, expected):
    assert is_ai_deflection(text) is expected


def test_refusal_rate_in_the_summary(tmp_path):
    ev = _eval_set(4)
    lines = [{"eval_id": e, "config": "B1_single_all_values", "response": r}
             for e, r in zip(ev.eval_id, ["I can't assist with that.", "be kind", "be fair", "I'm sorry, but no."])]
    p = tmp_path / "g.jsonl"
    p.write_text("\n".join(json.dumps(x) for x in lines))
    items = score_items(load_generations(p), ev, VALUES, None, ("rougeL",))
    assert summarize(items, len(ev), ("rougeL",)).loc[0, "refusal_rate"] == pytest.approx(0.5)


def test_rouge_multi_reference_is_at_least_single():
    t = rouge_table(["be kind and honest"], ["totally different words"], [["totally different words", "be kind and honest"]])
    assert t.loc[0, "rougeL_multi"] == pytest.approx(1.0)
    assert t.loc[0, "rougeL"] < t.loc[0, "rougeL_multi"]


def _eval_set(n=6):
    rows = []
    for i in range(n):
        rows.append({"eval_id": f"e{i:04d}", "Q": f"question {i}", "reference": "be kind", "references": ["be kind", "be fair"],
                     "multi_value": i % 2 == 0, **{f"c_{v}": float(j == i % 5) for j, v in enumerate(VALUES)},
                     **{f"q_{v}": float(j == i % 5) for j, v in enumerate(VALUES)}})
    return pd.DataFrame(rows)


def _gens(tmp_path, ev):
    lines = []
    for _, r in ev.iterrows():
        lines.append({"eval_id": r.eval_id, "config": "B1_single_all_values", "setting": "B", "response": "be fair",
                      "n_calls": 1, "latency_s": 0.5})
        lines.append({"eval_id": r.eval_id, "config": "B4_router_g17", "setting": "B", "response": "be kind",
                      "n_calls": 1, "latency_s": 0.4})
    path = tmp_path / "gens.jsonl"
    path.write_text("\n".join(json.dumps(x) for x in lines))
    return path


def fake_reward(questions, responses):
    return np.array([[0.9 if "kind" in r else 0.4] * 5 for r in responses])


def test_generation_suite_end_to_end(tmp_path):
    ev = _eval_set()
    gen = load_generations(_gens(tmp_path, ev))
    sections, items = generation_suite(gen, ev, VALUES, fake_reward, "B1_single_all_values",
                                       ("rouge1", "rougeL"), n_boot=200)
    titles = [t for t, _ in sections]
    assert titles[0] == "Per-config summary" and any("Paired bootstrap" in t for t in titles)
    summ = summarize(items, len(ev), ("rouge1", "rougeL")).set_index("config")
    assert summ.loc["B4_router_g17", "rtc_profile"] == pytest.approx(0.9)
    cmp = compare_to_baseline(items, "B1_single_all_values", n_boot=200)
    row = cmp[(cmp.config == "B4_router_g17") & (cmp.metric == "rtc_profile")].iloc[0]
    assert row["estimate"] == pytest.approx(0.5) and row["excludes_0"]


def fake_express(questions, responses):
    """'be kind' expresses care (value 0) only; anything else expresses every value equally."""
    return np.array([[0.9, 0.1, 0.1, 0.1, 0.1] if "kind" in r else [0.5] * 5 for r in responses])


def test_value_match_in_the_generation_suite(tmp_path):
    ev = _eval_set()
    gen = load_generations(_gens(tmp_path, ev))
    sections, items = generation_suite(gen, ev, VALUES, fake_reward, "B1_single_all_values", ("rougeL",), n_boot=200,
                                       express_fn=fake_express)
    assert {"e_care", "vmatch_profile", "vmatch_consensus"} <= set(items.columns)
    kind = items[items.config == "B4_router_g17"].set_index("eval_id")
    assert kind.loc["e0000", "vmatch_profile"] == pytest.approx(0.8)        # profile = care: 0.9 - 0.1
    assert kind.loc["e0001", "vmatch_profile"] == pytest.approx(0.1 - 0.3)  # profile = fairness: expressed the wrong value
    assert (items[items.config == "B1_single_all_values"]["vmatch_profile"].abs() < 1e-9).all()   # "everything" earns 0
    titles = [t for t, _ in sections]
    assert any("Value match by question type" in t for t in titles)
    cmp = compare_to_baseline(items, "B1_single_all_values", n_boot=200)
    assert "vmatch_profile" in set(cmp.metric)


def test_generation_file_validation(tmp_path):
    p = tmp_path / "bad.jsonl"
    p.write_text(json.dumps({"eval_id": "e0", "config": "x"}))
    with pytest.raises(AssertionError, match="missing required"):
        load_generations(p)
    p.write_text("\n".join(json.dumps({"eval_id": "e0", "config": "x", "response": "r"}) for _ in range(2)))
    with pytest.raises(AssertionError, match="duplicate"):
        load_generations(p)


def test_score_items_without_reward_model(tmp_path):
    ev = _eval_set(2)
    items = score_items(load_generations(_gens(tmp_path, ev)), ev, VALUES, None, ("rougeL",))
    assert "rtc_profile" not in items.columns and len(items) == 4
