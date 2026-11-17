from robustness import verdict


def test_verdict_from_a_ci_cell():
    assert verdict("+0.012 [+0.003, +0.020]") == "higher"
    assert verdict("-0.016 [-0.029, -0.002]") == "lower"
    assert verdict("+0.004 [-0.003, +0.011]") == "no difference"
    assert verdict("") == ""
