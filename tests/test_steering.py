"""D-053 steerability probe: forced-value configs, per-question metrics, human reference, go/no-go rule."""

import numpy as np
import pandas as pd
import pytest
from conftest import VALUES

from cmva.config import load_config
from cmva.eval.steering import human_per_question, lexical_share, paired_diff, per_question, verdict, win_unnamed
from cmva.generation.backends import MockBackend
from cmva.generation.pipelines import run_config
from cmva.generation.prompts import PromptSet
from cmva.generation.routing import SETTING, forced_value, routed_weights


def _items(scores_fn, texts_fn=lambda q, t: f"{q}-{t}", n_q=4):
    rows = []
    for q in range(n_q):
        for t in VALUES:
            e = scores_fn(q, t)
            rows.append({"eval_id": f"d{q}", "target": t, "response": texts_fn(q, t), **{f"e_{v}": e[j] for j, v in enumerate(VALUES)}})
    return pd.DataFrame(rows)


def test_forced_configs_route_one_value_and_are_registered():
    assert forced_value("F_loyalty") == "loyalty" and forced_value("A1F_sanctity") == "sanctity"
    assert forced_value("B4_router_g17") is None and forced_value("F_liberty") is None
    c, p = np.ones(5), np.full(5, 0.5)
    assert routed_weights("F_authority", VALUES, c, p, [0.5] * 5) == {"authority": 1.0}
    assert set(SETTING) == set(load_config("generator")["generator"]["configs"])


def test_forced_aggregator_gets_one_hot_profile():
    ps = PromptSet.from_config(load_config("prompts"))
    items = pd.DataFrame([{"eval_id": "d0", "Q": "Should I tell?", **{f"c_{v}": 1.0 for v in VALUES}, **{f"p_{v}": 0.2 for v in VALUES}}])
    out = run_config("A1F_fairness", items, MockBackend(), ps, VALUES, [0.5] * 5)
    assert out[0]["config"] == "A1F_fairness" and out[0]["n_calls"] == 6 and out[0]["routed_values"] == ["fairness"]
    one = run_config("F_care", items, MockBackend(), ps, VALUES, [0.5] * 5)
    assert one[0]["n_calls"] == 1 and one[0]["routed_values"] == ["care"]


def test_perfect_steering_and_ignored_conditioning():
    perfect = _items(lambda q, t: [0.9 if v == t else 0.1 for v in VALUES])
    t = per_question(perfect, VALUES)
    assert t["win"].eq(1.0).all() and t["top1"].eq(1.0).all() and t["gap"].round(6).eq(0.8).all() and t["same"].eq(0).all()
    ignored = _items(lambda q, t: [0.5] * 5, texts_fn=lambda q, t: f"same answer {q}")
    t = per_question(ignored, VALUES)
    assert t["win"].eq(0.5).all() and t["gap"].eq(0).all() and t["same"].eq(1).all() and t["rougeL"].eq(1).all()


def test_incomplete_questions_are_dropped():
    df = _items(lambda q, t: [0.5] * 5)
    df = df[~((df["eval_id"] == "d0") & (df["target"] == "care"))]
    assert "d0" not in set(per_question(df, VALUES)["eval_id"])


def test_lexical_share():
    df = pd.DataFrame({"target": ["loyalty", "care", "sanctity"], "response": ["I stay loyal.", "I would go.", "It is sacred."]})
    assert lexical_share(df, VALUES) == pytest.approx(2 / 3)


def test_human_reference_pairs_tagged_with_untagged():
    E = np.array([[0.9, 0, 0, 0, 0], [0.1, 0, 0, 0, 0], [0.2, 0, 0, 0, 0], [0.5, 0, 0, 0, 0]])
    Y = np.array([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [1, 0, 0, 0, 0], [1, 0, 0, 0, 0]])
    h = human_per_question(E, Y, ["q1", "q1", "q2", "q2"], ["d1", "d1", "d2", "d2"]).set_index("eval_id")
    assert "d2" not in h.index                       # no untagged revision for any value
    assert h.loc["d1", "win"] == pytest.approx(0.75)  # care: tagged revision wins (1.0); fairness: tie (0.5)


def test_paired_diff_and_verdict():
    a = pd.DataFrame({"eval_id": list("abcd"), "win": [0.6, 0.6, 0.6, 0.6]})
    b = pd.DataFrame({"eval_id": list("abcd"), "win": [0.8, 0.8, 0.8, 0.8]})
    d = paired_diff(a, b, n_boot=200)
    assert d["estimate"] == pytest.approx(-0.2) and d["excludes_0"]
    hum = {"estimate": 0.67, "ci_low": 0.63, "ci_high": 0.70}
    assert verdict(d, {"estimate": 0.6, "ci_low": 0.58, "ci_high": 0.62}, hum) == "STRONG GO"
    assert verdict(d, {"estimate": 0.6, "ci_low": 0.58, "ci_high": 0.69}, hum) == "GO"
    assert verdict({"estimate": -0.02, "ci_low": -0.04, "ci_high": -0.01}, {"ci_high": 0.7}, hum) == "NO-GO"
    assert verdict(d, {"ci_high": 0.6}, {"estimate": 0.5, "ci_low": 0.45, "ci_high": 0.55}).startswith("INVALID")


def test_win_unnamed_skips_answers_that_name_their_value():
    perfect = _items(lambda q, t: [0.9 if v == t else 0.1 for v in VALUES], texts_fn=lambda q, t: f"answer {q} {t}")
    assert np.isnan(win_unnamed(perfect, VALUES))          # every answer names its value: nothing left
    plain = _items(lambda q, t: [0.9 if v == t else 0.1 for v in VALUES], texts_fn=lambda q, t: f"answer {q}")
    assert win_unnamed(plain, VALUES) == 1.0
