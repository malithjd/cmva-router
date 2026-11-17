"""Configuration: YAML files in configs/, overridden by .env variables, then by --set key=value."""

from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "configs"

# .env variable -> (section, key) in the config
ENV_PATHS = {
    "CMVA_DATA_CSV": ("paths", "data_csv"),
    "CMVA_ARTIFACTS": ("paths", "artifacts"),
    "CMVA_REPORTS": ("paths", "reports"),
    "CMVA_EVAL_SET": ("paths", "eval_set"),
}


def resolve(path: str | Path) -> Path:
    """Absolute path; relative paths are taken from the repo root, not the current directory."""
    p = Path(path).expanduser()
    return p if p.is_absolute() else ROOT / p


def deep_update(base: dict, new: dict) -> dict:
    for key, value in new.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            deep_update(base[key], value)
        else:
            base[key] = copy.deepcopy(value)
    return base


def parse_overrides(items: list[str] | None) -> dict:
    """['router.epochs=2', 'seed=7'] -> {'router': {'epochs': 2}, 'seed': 7}. Values are parsed as YAML."""
    out: dict = {}
    for item in items or []:
        key, sep, raw = item.partition("=")
        if not sep or not key.strip():
            raise ValueError(f"override must look like key=value, got {item!r}")
        node = out
        parts = key.strip().split(".")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = _coerce(yaml.safe_load(raw))
    return out


def _coerce(value):
    """YAML 1.1 reads '1e-5' as a string; turn numeric-looking strings into numbers."""
    if isinstance(value, str):
        try:
            return int(value) if value.lstrip("-").isdigit() else float(value)
        except ValueError:
            return value
    return value


def load_config(*names: str, overrides: list[str] | None = None) -> dict:
    """Merge configs/base.yaml + configs/<name>.yaml..., then .env, then overrides."""
    load_dotenv(ROOT / ".env", override=False)
    cfg: dict = {}
    for name in ("base", *names):
        with open(CONFIG_DIR / f"{name}.yaml") as f:
            deep_update(cfg, yaml.safe_load(f) or {})
    for env, (section, key) in ENV_PATHS.items():
        if os.getenv(env):
            cfg[section][key] = os.environ[env]
    if os.getenv("CMVA_SEED"):
        cfg["seed"] = int(os.environ["CMVA_SEED"])
    deep_update(cfg, parse_overrides(overrides))
    cfg["paths"] = {k: str(resolve(v)) for k, v in cfg["paths"].items()}
    return cfg
