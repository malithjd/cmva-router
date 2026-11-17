from pathlib import Path

import pytest

from cmva.config import ROOT, load_config, parse_overrides


def test_parse_overrides_types_and_nesting():
    out = parse_overrides(["router.epochs=3", "seed=7", "router.tfidf.C_grid=[1, 2]", "runtime.mixed_precision=false"])
    assert out == {"router": {"epochs": 3, "tfidf": {"C_grid": [1, 2]}}, "seed": 7, "runtime": {"mixed_precision": False}}
    assert parse_overrides(["router.lr=1e-5"]) == {"router": {"lr": 1e-5}}     # YAML 1.1 would give a string
    with pytest.raises(ValueError):
        parse_overrides(["no_equals_sign"])


def test_load_config_merges_and_resolves(monkeypatch):
    monkeypatch.setenv("CMVA_DATA_CSV", "data/processed/other.csv")
    cfg = load_config("router", "eval", overrides=["router.epochs=2"])
    assert cfg["router"]["epochs"] == 2 and cfg["router"]["lr"] == 1e-5
    assert cfg["values"] == ["care", "fairness", "loyalty", "authority", "sanctity"]
    assert Path(cfg["paths"]["data_csv"]) == ROOT / "data/processed/other.csv"
    assert cfg["eval"]["n_bootstrap"] == 2000
