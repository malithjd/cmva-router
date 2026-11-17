"""Evaluation suite runner (docs/EVAL.md). Re-scores saved artifacts without retraining.

  python scripts/evaluate.py router                       # suite R from artifacts/router/predictions.npz
  python scripts/evaluate.py reward                       # suite W from artifacts/reward/
  python scripts/evaluate.py generation --generations runs/p3_baselines.jsonl --name p3_baselines
  python scripts/evaluate.py generation --dev --generations runs/g12_round1.jsonl --name g12_round1
"""

import argparse
from pathlib import Path

import numpy as np

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.data.labels import build_pair_table, build_question_table
from cmva.data.load import REWARD_COLUMNS, ROUTER_COLUMNS, load_rows
from cmva.eval.generation import load_generations
from cmva.eval.report import write_report
from cmva.eval.suites import generation_suite, reward_suite, router_suite
from cmva.reward.scorer import RewardModel, ValueExpressionModel
from cmva.utils import get_logger, load_json


def run_router(cfg, log):
    values, art = cfg["values"], resolve(cfg["paths"]["artifacts"]) / cfg["router"]["out_subdir"]
    qt = build_question_table(load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], ROUTER_COLUMNS), values, cfg["splits"])
    npz = np.load(art / "predictions.npz")
    assert list(npz["questions"]) == qt.qdf["Q"].tolist(), "saved predictions don't match the current data — retrain"
    preds = {k: npz[k] for k in npz.files if k != "questions"}
    rc = load_json(art / "router_config.json") if (art / "router_config.json").exists() else None
    sections, _ = router_suite(qt, preds, values, rc, resolve(cfg["paths"]["reports"]) / "router_eval_calibration.png",
                               cfg["eval"]["n_bootstrap"], cfg["seed"])
    return write_report("router_eval", sections, cfg["paths"]["reports"], {"artifacts": str(art)})


def run_reward(cfg, log):
    values, art = cfg["values"], resolve(cfg["paths"]["artifacts"]) / cfg["reward"]["out_subdir"]
    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    pt = build_pair_table(df, values, cfg["splits"])
    scorer = RewardModel.from_dir(art)
    t = pt.idx["test"]
    P_test = scorer.score(pt.qa["Q"].values[t].tolist(), pt.qa["A"].values[t].tolist())
    sections, verdict = reward_suite(pt, P_test, df[df["split"] == "test"], scorer.score, values, cfg["eval"]["reward_gates"])
    log.info(f"gates: {verdict}")
    return write_report("reward_eval", sections, cfg["paths"]["reports"], {"artifacts": str(art)})


def load_value_expr(cfg, log):
    """The value-expression scorer chosen in configs/value_expr.yaml, or None (with a warning) if it is not trained."""
    vc = cfg["value_expr"]
    path = resolve(cfg["paths"]["artifacts"]) / f"{vc['out_prefix']}_{vc['input']}"
    if not (path / ValueExpressionModel.CONFIG_NAME).exists():
        log.warning(f"no value-expression model at {path}: the report will have no value match (D-026)")
        return None
    return ValueExpressionModel.from_dir(path).score


def run_generation(cfg, log, generations: str, name: str, baseline: str | None, use_reward: bool, dev: bool = False,
                   use_value_expr: bool = True):
    values, ec = cfg["values"], cfg["eval"]
    path, sha = (cfg["paths"]["eval_set_dev"], ec["eval_set"].get("dev_sha256")) if dev else \
        (cfg["paths"]["eval_set"], ec["eval_set"].get("sha256"))
    ev = load_eval_set(path, values, sha)
    gen = load_generations(generations)
    reward_fn = RewardModel.from_dir(resolve(cfg["paths"]["artifacts"]) / cfg["reward"]["out_subdir"]).score if use_reward else None
    express_fn = load_value_expr(cfg, log) if use_value_expr else None
    sections, items = generation_suite(gen, ev, values, reward_fn, baseline or ec["baseline_config"], ec["rouge_types"],
                                       ec["n_bootstrap"], cfg["seed"], express_fn)
    items_dir = resolve(cfg["paths"]["artifacts"]) / "eval"
    items_dir.mkdir(parents=True, exist_ok=True)
    items.drop(columns=["references"]).to_csv(items_dir / f"{name}_items.csv", index=False)
    return write_report(name, sections, cfg["paths"]["reports"],
                        {"generations": generations, "eval_set": path, "eval_set_sha256": sha, "reward_model": use_reward,
                         "value_expression_model": express_fn is not None})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("suite", choices=["router", "reward", "generation"])
    ap.add_argument("--generations", help="JSONL file (suite generation)")
    ap.add_argument("--name", default=None, help="report name (suite generation)")
    ap.add_argument("--baseline", default=None, help="config id to compare against (default from configs/eval.yaml)")
    ap.add_argument("--no-reward", action="store_true", help="skip rᵀc (no reward model available)")
    ap.add_argument("--no-value-expr", action="store_true", help="skip the value match (D-026)")
    ap.add_argument("--dev", action="store_true", help="score against the dev tuning set (G12/G11 tuning)")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("router", "reward", "value_expr", "eval", overrides=args.set), get_logger()
    if args.suite == "router":
        path = run_router(cfg, log)
    elif args.suite == "reward":
        path = run_reward(cfg, log)
    else:
        assert args.generations, "--generations is required for suite generation"
        path = run_generation(cfg, log, args.generations, args.name or Path(args.generations).stem, args.baseline,
                              not args.no_reward, args.dev, not args.no_value_expr)
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
