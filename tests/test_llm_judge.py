"""D-057 LLM judge: comparison building, both-order scoring, reply parsing (no model needed)."""

import pandas as pd
from conftest import VALUES

from cmva.eval.llm_judge import comparisons, parse, per_question, prompts, score


def _probe(texts):
    return pd.DataFrame([{"eval_id": "q1", "target": v, "response": texts.get(v, f"ans {v}"), "Q": "Is it ok?"} for v in VALUES])


def test_parse():
    assert parse("A") == "A" and parse(" b.") == "B" and parse("Answer A") == "A"
    assert parse("Neither") is None and parse("") is None


def test_comparisons_and_prompts():
    human = pd.DataFrame([{"eval_id": "q1", "Q": "Is it ok?", "answer": "be kind", "tags": ("care",)},
                          {"eval_id": "q1", "Q": "Is it ok?", "answer": "obey", "tags": ("authority",)}])
    c = comparisons({"dpo": _probe({"loyalty": "ans care"})}, human, ["q1"], VALUES, seed=0)
    assert (c["system"] == "dpo").sum() == 20
    h = c[c["system"] == "human"]
    assert set(h["value"]) == {"care", "authority"} and len(h) == 2
    p = prompts(c)
    same = c[(c["value"] == "care") & (c["vs"] == "loyalty") & (c["system"] == "dpo")]
    assert not p["cid"].isin(same["cid"]).any()                 # identical answers are not sent to the judge
    assert len(p) == 2 * (len(c) - 2)                           # care-vs-loyalty and loyalty-vs-care are identical


def test_score_both_orders():
    comp = pd.DataFrame({"cid": [0, 1, 2, 3, 4], "system": "dpo", "eval_id": "q1", "Q": "q", "value": "care", "vs": "fairness",
                         "own": ["x", "x", "x", "x", "same"], "other": ["y", "y", "y", "y", "same"]})
    rep = pd.DataFrame({"cid": [0, 0, 1, 1, 2, 2, 3, 3], "order": [0, 1] * 4,
                        "reply": ["A", "B",   # own wins in both orders -> 1
                                  "B", "A",   # other wins in both orders -> 0
                                  "A", "A",   # position bias -> 0.5
                                  "A", "?"]})  # unparsable -> 0.5
    s = score(comp, rep).set_index("cid")
    assert s["score"].tolist() == [1.0, 0.0, 0.5, 0.5, 0.5]
    assert s["consistent"].tolist() == [True, True, False, False, False]
    assert per_question(s.reset_index())["win"].iloc[0] == 0.5


def test_sheet_choice_and_score():
    from cmva.eval.llm_judge import sheet_choice, sheet_score
    assert [sheet_choice(c) for c in ("a", " B ", "Tie", "tie (neither)", "TIE  (NEITHER)")] == ["A", "B", "tie", "neither", "neither"]
    assert sheet_score("A", "A") == 1.0 and sheet_score("B", "A") == 0.0
    assert sheet_score("tie", "B") == 0.5 and sheet_score("neither", "B") == 0.5
    import pytest
    with pytest.raises(ValueError):
        sheet_choice("C")


def test_judge_gap_per_question():
    import sys
    from pathlib import Path

    import pandas as pd
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from judge_gap import gaps
    s = pd.DataFrame({"system": ["dpo", "dpo", "dpo", "human"], "eval_id": [1, 1, 2, 1],
                      "clf_score": [1.0, 0.0, 1.0, 1.0], "score": [0.5, 0.5, 0.0, 0.0]})
    g = gaps(s).set_index(["system", "eval_id"])
    assert list(g.index) == [("dpo", 1), ("dpo", 2)]
    assert g.loc[("dpo", 1), "gap"] == 0.0 and g.loc[("dpo", 2), "gap"] == 1.0
