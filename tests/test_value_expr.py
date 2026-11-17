"""Value-expression model pieces (D-026): label table, the specificity check, and the value-match metric."""

import numpy as np
import pytest
from conftest import SPLITS, VALUES

from cmva.data.labels import build_revision_table
from cmva.eval.expression_checks import score_correlation, within_question_specificity
from cmva.reward.scorer import value_match


def test_revision_table_has_one_row_per_question_and_revision(rows_df):
    rv = build_revision_table(rows_df, VALUES, SPLITS)
    assert len(rv.rv) == len(rows_df.drop_duplicates(["Q", "worker_answer"]))
    assert rv.Y_soft.shape == (len(rv.rv), len(VALUES)) and set(np.unique(rv.Y_hard)) <= {0, 1}
    assert sum(len(i) for i in rv.idx.values()) == len(rv.rv)
    assert (rv.Y_soft.sum(1) > 0).all()                       # every revision follows a RoT with at least one value


def _two_questions():
    """q1: revision 0 written for care, revision 1 for fairness. q2: revision 2 for care, 3 and 4 not."""
    questions = ["q1", "q1", "q2", "q2", "q2"]
    Y = np.array([[1, 0], [0, 1], [1, 0], [0, 0], [0, 0]])
    return questions, Y


def test_specificity_is_one_for_a_model_that_reads_the_answer():
    questions, Y = _two_questions()
    table, overall = within_question_specificity(Y * 0.8 + 0.1, Y, questions, ["care", "fairness"], n_boot=50)
    assert overall["estimate"] == pytest.approx(1.0) and overall["questions"] == 2
    assert table.set_index("value").loc["care", "questions"] == 2 and table.set_index("value").loc["fairness", "questions"] == 1


def test_specificity_is_exactly_chance_for_a_model_that_reads_only_the_question():
    questions, Y = _two_questions()
    P = np.array([[0.9, 0.2], [0.9, 0.2], [0.3, 0.7], [0.3, 0.7], [0.3, 0.7]])   # same scores for every revision of a question
    _, overall = within_question_specificity(P, Y, questions, ["care", "fairness"], n_boot=50)
    assert overall["estimate"] == pytest.approx(0.5) and overall["ci_low"] == pytest.approx(0.5)


def test_specificity_without_any_comparable_pair():
    _, overall = within_question_specificity(np.array([[0.5]]), np.array([[1]]), ["q"], ["care"], n_boot=10)
    assert overall["questions"] == 0 and np.isnan(overall["estimate"])


def test_value_match_rewards_the_profile_values_and_penalises_the_others():
    E = np.array([[0.9, 0.1, 0.8, 0.2, 0.3]])
    assert value_match(E, [[1, 0, 1, 0, 0]])[0] == pytest.approx(0.85 - 0.2)
    assert value_match(E, [[0, 1, 0, 1, 0]])[0] == pytest.approx(0.15 - (0.9 + 0.8 + 0.3) / 3)   # wrong values: negative
    assert value_match(np.full((1, 5), 0.9), [[1, 0, 0, 0, 0]])[0] == pytest.approx(0.0)        # "express everything" earns nothing
    assert value_match(E, [[1, 1, 1, 1, 1]])[0] == pytest.approx(E.mean())                       # no off-profile values


def test_score_correlation():
    rng = np.random.default_rng(0)
    base = rng.random(200)
    same = np.stack([base, base * 0.9 + 0.05], axis=1)
    assert score_correlation(same, ["a", "b"])[1] == pytest.approx(1.0)
    assert abs(score_correlation(rng.random((2000, 2)), ["a", "b"])[1]) < 0.1
