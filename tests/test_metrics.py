import numpy as np
from sklearn.metrics import f1_score

from cmva.eval.classification import auc_per_value, ece, f1_per_value, tune_thresholds
from cmva.eval.stats import mean_diff_ci, paired_bootstrap


def test_vectorised_f1_matches_sklearn(rng):
    y = rng.integers(0, 2, (300, 5))
    pred = rng.integers(0, 2, (300, 5))
    y[:, 4] = 0
    pred[:, 4] = 0                                     # empty column: sklearn zero_division=0 -> 0
    ours = f1_per_value(pred, y)
    ref = [f1_score(y[:, j], pred[:, j], zero_division=0) for j in range(5)]
    np.testing.assert_allclose(ours, ref)


def test_thresholds_improve_f1_for_rare_label(rng):
    y = (rng.random((2000, 1)) < 0.1).astype(int)
    P = np.clip(0.25 * y + rng.random((2000, 1)) * 0.3, 0, 1)   # positives score higher but stay < 0.5
    th = tune_thresholds(P, y)
    assert 0.05 <= th[0] < 0.5
    assert f1_per_value(P >= th, y)[0] > f1_per_value(P >= 0.5, y)[0]


def test_ece_zero_when_predictions_equal_soft_labels(rng):
    Y = rng.random((500, 5))
    assert ece(Y, Y) < 1e-12


def test_auc_ignores_masked_and_tied_pairs():
    Y = np.array([[1, 0], [0, 0], [0.5, 1], [1, 0]], dtype=float)
    M = np.array([[1, 0], [1, 0], [1, 1], [1, 0]], dtype=float)
    P = np.array([[0.9, 0.1], [0.2, 0.1], [0.5, 0.9], [0.8, 0.1]])
    df = auc_per_value(P, Y, M, ["a", "b"])
    assert df.loc[0, "pairs"] == 3 and df.loc[0, "AUC"] == 1.0          # tie (0.5) dropped
    assert np.isnan(df.loc[1, "AUC"])                                     # single class -> undefined


def test_paired_bootstrap_detects_gain_and_null(rng):
    base = rng.random(400)
    better = base + 0.05 + rng.normal(0, 0.01, 400)
    assert mean_diff_ci(better, base, n_boot=500)["excludes_0"]
    same = mean_diff_ci(base, base + rng.normal(0, 0.01, 400) * 0, n_boot=500)
    assert not same["excludes_0"]
    r1 = paired_bootstrap(lambda i: better[i].mean() - base[i].mean(), 400, n_boot=200, seed=3)
    r2 = paired_bootstrap(lambda i: better[i].mean() - base[i].mean(), 400, n_boot=200, seed=3)
    assert r1 == r2
