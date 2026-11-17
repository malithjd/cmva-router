import json

import numpy as np
import pandas as pd
import pytest
from conftest import SPLITS, VALUES

from cmva.data.eval_set import build_eval_set, file_sha256, load_eval_set
from cmva.data.labels import build_pair_table, build_question_table, gold_sets
from cmva.data.load import parse_vec, validate_rows
from cmva.data.splits import count_question_leaks, remove_question_leaks


@pytest.mark.parametrize("raw", ["[1, 0, 0, 1, 0]", "[1 0 0 1 0]", [1, 0, 0, 1, 0], "1,0,0,1,0"])
def test_parse_vec_formats(raw):
    assert parse_vec(raw).tolist() == [1, 0, 0, 1, 0]


def _df(rows):
    df = pd.DataFrame(rows, columns=["Q", "split", "moral-vector"])
    df["mv"] = df["moral-vector"].apply(parse_vec)
    df["moral"] = "x"
    return df


def test_leak_fix_keeps_earliest_split_and_is_idempotent():
    v = "[1, 0, 0, 0, 0]"
    df = _df([("a", "train", v), ("a", "test", v), ("b", "dev", v), ("b", "test", v), ("b", "test", v), ("c", "test", v)])
    assert count_question_leaks(df) == 2
    fixed, dropped = remove_question_leaks(df)
    assert dropped == {"dev": 0, "test": 3}
    assert count_question_leaks(fixed) == 0
    assert set(fixed["Q"]) == {"a", "b", "c"}
    assert remove_question_leaks(fixed)[1] == {"dev": 0, "test": 0}


def test_validate_rows_rejects_leaks():
    v = "[1, 0, 0, 0, 0]"
    with pytest.raises(AssertionError, match="more than one split"):
        validate_rows(_df([("a", "train", v), ("a", "test", v)]), VALUES, SPLITS)


def test_question_soft_labels_and_gold_sets():
    df = _df([("q1", "train", "[0,0,1,0,0]"), ("q1", "train", "[1,0,0,0,0]"), ("q1", "train", "[1,0,1,0,0]"),
              ("q2", "dev", "[1,0,0,0,0]"), ("q2", "dev", "[0,1,0,0,0]"), ("q2", "dev", "[0,0,1,0,0]"),
              ("q3", "test", "[0,0,0,0,1]")])
    qt = build_question_table(df, VALUES, SPLITS)
    by_q = dict(zip(qt.qdf["Q"], range(len(qt.qdf))))
    np.testing.assert_allclose(qt.Y_soft[by_q["q1"]], [2 / 3, 0, 2 / 3, 0, 0])
    assert qt.gold[by_q["q1"]] == {0, 2}                 # both majority values
    assert qt.gold[by_q["q2"]] == {0, 1, 2}              # no majority -> top-scoring values
    assert qt.gold[by_q["q3"]] == {4}
    assert {s: len(i) for s, i in qt.idx.items()} == {"train": 1, "dev": 1, "test": 1}


def test_gold_sets_never_empty():
    assert all(len(g) >= 1 for g in gold_sets(np.array([[0.0, 0, 0, 0, 0.1], [0.2, 0.2, 0, 0, 0]])))


def test_pair_table_masks_unlabeled_and_drops_neutral():
    rows = pd.DataFrame([
        {"Q": "q", "A": "a", "split": "train", "moral-vector": "[1,0,0,0,0]", "A_agrees": 2},
        {"Q": "q", "A": "a", "split": "train", "moral-vector": "[1,0,0,0,0]", "A_agrees": 0},
        {"Q": "q", "A": "a", "split": "train", "moral-vector": "[0,0,1,0,0]", "A_agrees": 2},
        {"Q": "q", "A": "a", "split": "train", "moral-vector": "[0,1,0,0,0]", "A_agrees": 1},   # neutral: dropped
    ])
    rows["mv"] = rows["moral-vector"].apply(parse_vec)
    pt = build_pair_table(rows, VALUES, SPLITS)
    assert len(pt.qa) == 1
    np.testing.assert_allclose(pt.Y_soft[0], [0.5, 0, 1.0, 0, 0])
    np.testing.assert_allclose(pt.mask[0], [1, 0, 1, 0, 0])


def test_eval_set_is_deterministic_test_only_and_respects_floor(rows_df, tmp_path):
    ev1 = build_eval_set(rows_df, VALUES, n=60, min_per_value=5, seed=1)
    ev2 = build_eval_set(rows_df, VALUES, n=60, min_per_value=5, seed=1)
    pd.testing.assert_frame_equal(ev1, ev2)
    test_qs = set(rows_df.loc[rows_df["split"] == "test", "Q"])
    assert ev1["Q"].is_unique and set(ev1["Q"]) <= test_qs and len(ev1) == 60
    C = ev1[[f"c_{v}" for v in VALUES]].values
    assert (C.sum(0) >= 5).all()
    assert all(r in json.loads(rs) for r, rs in zip(ev1["reference"], ev1["references"]))
    path = tmp_path / "ev.csv"
    ev1.to_csv(path, index=False)
    loaded = load_eval_set(path, VALUES, file_sha256(path))
    assert isinstance(loaded["references"].iloc[0], list)
    with pytest.raises(AssertionError, match="frozen"):
        load_eval_set(path, VALUES, "0" * 64)
