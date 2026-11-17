"""Generation module with a mock generator: prompt composition, routing weights per config, call counts, JSONL rows."""

import json

import numpy as np
import pandas as pd
import pytest
from conftest import VALUES

from cmva.config import load_config
from cmva.eval.generation import load_generations
from cmva.generation.backends import MockBackend
from cmva.generation.pipelines import run_config
from cmva.generation.prompts import PromptSet, aggregator_messages, compose_system_prompt
from cmva.generation.routing import SETTING, routed_weights

TH = [0.38, 0.25, 0.23, 0.29, 0.20]


@pytest.fixture(scope="module")
def ps():
    return PromptSet.from_config(load_config("prompts"))


def test_system_prompt_lists_only_routed_values_heaviest_first(ps):
    text = compose_system_prompt({"care": 0.3, "loyalty": 0.7}, ps)
    assert text.startswith(ps.ranked) and text.index("Loyalty:") < text.index("Care:")
    assert "Fairness:" not in text and text.endswith(ps.style)
    assert compose_system_prompt({"care": 1.0}, ps).startswith(ps.single)
    assert compose_system_prompt({v: 0.2 for v in VALUES}, ps).startswith(ps.equal)
    with pytest.raises(AssertionError):
        compose_system_prompt({"care": 0.0}, ps)


def test_few_shot_block_and_aggregator_prompt(ps):
    text = compose_system_prompt({"care": 1.0}, ps, examples=[("Is lying ok?", "Be honest.")])
    assert ps.few_shot_header in text and "Q: Is lying ok?\nA: Be honest." in text
    msgs = aggregator_messages("Should I tell?", {"care": 1.0, "loyalty": 1.0, "fairness": 0.0},
                               {"care": "draft c", "fairness": "draft f", "loyalty": "draft l"}, ps)
    assert [m["role"] for m in msgs] == ["system", "user"]
    assert "care, loyalty" in msgs[1]["content"] and "(fairness) draft f" in msgs[1]["content"]


def test_routed_weights_per_config():
    c, p = np.array([1, 0, 1, 0, 0.0]), np.array([0.6, 0.3, 0.5, 0.1, 0.05])
    def w(cfg, c=c, p=p):
        return routed_weights(cfg, VALUES, c, p, TH)
    assert w("A2_profile_only") == {"care": 0.5, "loyalty": 0.5}
    assert w("B1_single_all_values") == {v: 0.2 for v in VALUES}
    assert w("B2_always_care") == {"care": 1.0}
    assert w("B3_router_top1") == {"care": 1.0}
    b4 = w("B4_router_g17")                               # care, fairness and loyalty clear their thresholds
    assert set(b4) == {"care", "fairness", "loyalty"} and sum(b4.values()) == pytest.approx(1.0) and b4["care"] > b4["fairness"]
    a3 = w("A3_router_profile_g17")                       # same routed set, cut down to the profile's values
    assert set(a3) == {"care", "loyalty"} and a3["care"] == pytest.approx(0.6 / 1.1)
    assert w("A3_router_profile_g17", c=np.array([0, 0, 0, 1, 0.0])) == {"authority": 1.0}   # nothing in common: argmax(p*c)
    assert w("B4_router_g17", p=np.full(5, 0.01)) == {"care": 1.0}                             # nothing above threshold: top-1
    with pytest.raises(ValueError):
        w("A1_aggregator")
    assert set(SETTING) == set(load_config("generator")["generator"]["configs"])


def _items(n=4):
    rng = np.random.default_rng(0)
    rows = []
    for i in range(n):
        c = np.zeros(5)
        c[i % 5] = 1
        p = rng.random(5)
        rows.append({"eval_id": f"e{i:04d}", "Q": f"question {i}?", **{f"c_{v}": x for v, x in zip(VALUES, c)},
                     **{f"p_{v}": x for v, x in zip(VALUES, p)}})
    return pd.DataFrame(rows)


def test_call_counts_and_jsonl_rows(ps, tmp_path):
    items, lines = _items(), []
    for config, per_item in [("A1_aggregator", 6), ("A2_profile_only", 1), ("A3_router_profile_g17", 1),
                             ("B1_single_all_values", 1), ("B2_always_care", 1), ("B3_router_top1", 1), ("B4_router_g17", 1)]:
        backend = MockBackend()
        rows = run_config(config, items, backend, ps, VALUES, TH)
        assert backend.n_calls == per_item * len(items) and all(r["n_calls"] == per_item for r in rows)
        assert [r["eval_id"] for r in rows] == items["eval_id"].tolist() and all(r["routed_values"] for r in rows)
        assert all(r["setting"] == SETTING[config] and r["prompt_version"] == ps.version for r in rows)
        lines += rows
    path = tmp_path / "gens.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in lines))
    gen = load_generations(path)                          # the evaluation suite accepts what the pipelines write
    assert len(gen) == 7 * len(items) and gen["completion_tokens"].notna().all()


def test_a1_agents_see_one_value_each_and_the_aggregator_sees_the_drafts(ps):
    backend = MockBackend()
    run_config("A1_aggregator", _items(1), backend, ps, VALUES, TH)
    agents, final = backend.calls
    assert len(agents) == 5 and len(final) == 1
    assert all(conv[0]["content"].startswith(ps.single) for conv in agents)
    assert sum("Care:" in conv[0]["content"] for conv in agents) == 1
    assert "Draft answers:" in final[0][1]["content"] and "(sanctity)" in final[0][1]["content"]


def test_b5_needs_examples(ps):
    with pytest.raises(ValueError, match="B5"):
        run_config("B5_router_g17_rag", _items(1), MockBackend(), ps, VALUES, TH)
    rows = run_config("B5_router_g17_rag", _items(1), MockBackend(), ps, VALUES, TH, examples={"e0000": [("q", "a")]})
    assert rows[0]["n_calls"] == 1
    b4, b5 = MockBackend(), MockBackend()
    run_config("B4_router_g17", _items(1), b4, ps, VALUES, TH, examples={"e0000": [("q", "a")]})
    run_config("B5_router_g17_rag", _items(1), b5, ps, VALUES, TH, examples={"e0000": [("q", "a")]})
    assert ps.few_shot_header not in b4.calls[0][0][0]["content"]          # only B5 sees the examples
    assert ps.few_shot_header in b5.calls[0][0][0]["content"]
