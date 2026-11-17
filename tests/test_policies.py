import numpy as np

from cmva.router.calibration import apply_temperature, fit_temperature
from cmva.router.policies import best_policy, make_policies, policy_table, select, set_f1, tune_entropy_cutoffs


def test_fixed_k_policies():
    P = np.array([[0.9, 0.1, 0.7, 0.2, 0.05]])
    assert select(P, "top1") == [{0}]
    assert select(P, "top2") == [{0, 2}]


def test_threshold_policy_falls_back_to_argmax_and_caps_k():
    th = np.full(5, 0.5)
    assert select(np.array([[0.3, 0.1, 0.2, 0.1, 0.1]]), "threshold", th=th) == [{0}]
    assert len(select(np.array([[0.9, 0.9, 0.9, 0.9, 0.9]]), "threshold", th=th, k_max=3)[0]) == 3


def test_entropy_policy_confident_vs_flat():
    confident = np.array([[0.95, 0.01, 0.01, 0.01, 0.01]])
    flat = np.array([[0.5, 0.5, 0.5, 0.5, 0.5]])
    assert len(select(confident, "entropy", h=(0.5, 0.8))[0]) == 1
    assert len(select(flat, "entropy", h=(0.5, 0.8), k_max=3)[0]) == 3


def test_set_f1_example_from_docs():
    assert abs(set_f1({0}, {0, 2}) - 2 / 3) < 1e-9
    assert set_f1({1}, {0}) == 0.0


def test_policy_table_and_tuning(rng):
    P = rng.random((60, 5))
    gold = [{int(np.argmax(p))} for p in P]
    idx = {"dev": np.arange(30), "test": np.arange(30, 60)}
    h = tune_entropy_cutoffs(P[:30], gold[:30])
    assert 0 < h[0] < h[1] <= 1
    table = policy_table(P, gold, idx, make_policies(np.full(5, 0.5), h))
    assert set(table["policy"]) == {"top-1", "top-2", "threshold", "entropy"}
    assert best_policy(table) == "top-1"          # gold is exactly the argmax here


def test_temperature_softens_overconfident_logits(rng):
    y = rng.random((400, 5))
    logits = 4 * np.log(y / (1 - y))               # 4x over-confident
    T = fit_temperature(logits, y)
    assert np.all(T > 2)
    np.testing.assert_allclose(apply_temperature(logits, T), y, atol=0.05)
