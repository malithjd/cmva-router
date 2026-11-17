"""G12 prompt tuning (D-035): score one round's dev runs and apply the acceptance rule fixed before round 1.

  python scripts/g12_select.py --round 1 --versions v0,g12_r1a,g12_r1b     # first = incumbent
      reads artifacts/runs/g12_r1_<version>.jsonl  ->  reports/g12_round1.md, prints the winner

Rule: candidates must pass the guards (pooled refusal rate, ROUGE-L multi vs the incumbent, answers over the word
limit); the best passing candidate on value match (profile), mean over the configs, replaces the incumbent only if
the paired-bootstrap 95% CI of (candidate - incumbent) excludes 0. Pairs are question x config; resampled by question.
"""

import argparse

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.eval.generation import load_generations, score_items
from cmva.eval.report import write_report
from cmva.reward.scorer import RewardModel, ValueExpressionModel
from cmva.utils import get_logger


def clustered_diff_ci(cand: pd.DataFrame, inc: pd.DataFrame, metric: str, n_boot: int, seed: int) -> dict:
    """Mean (candidate - incumbent) over question x config pairs, CI by resampling questions."""
    d = (cand.set_index(["eval_id", "config"])[metric] - inc.set_index(["eval_id", "config"])[metric]).dropna()
    per_q = d.groupby(level="eval_id").agg(["sum", "size"])
    s, n = per_q["sum"].values, per_q["size"].values
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        k = rng.integers(0, len(s), len(s))
        boots.append(s[k].sum() / n[k].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"estimate": float(d.mean()), "ci_low": float(lo), "ci_high": float(hi), "excludes_0": bool(lo > 0 or hi < 0),
            "pairs": int(len(d))}


def decide(items: pd.DataFrame, versions: list[str], rule: dict, max_words: int, n_boot: int, seed: int) -> tuple[pd.DataFrame, dict]:
    inc_name = versions[0]
    pooled = items.assign(over=items["words"] > max_words).groupby("version").agg(
        vmatch_profile=("vmatch_profile", "mean"), rtc_profile=("rtc_profile", "mean"), rougeL_multi=("rougeL_multi", "mean"),
        refusal=("refusal", "mean"), ai_deflection=("ai_deflection", "mean"), over_words=("over", "mean"),
        words_mean=("words", "mean"), answers=("words", "size")).reindex(versions)
    inc = items[items["version"] == inc_name]
    rows, passing = [], []
    for v in versions[1:]:
        cand = items[items["version"] == v]
        guards = {"refusal": pooled.loc[v, "refusal"] <= rule["max_refusal"],
                  "rouge": pooled.loc[v, "rougeL_multi"] >= pooled.loc[inc_name, "rougeL_multi"] - rule["rouge_tolerance"],
                  "length": pooled.loc[v, "over_words"] <= rule["max_over_words"]}
        ci = clustered_diff_ci(cand, inc, "vmatch_profile", n_boot, seed)
        rows.append({"candidate": v, **{f"guard_{k}": ok for k, ok in guards.items()}, **{f"vmatch_diff_{k}": x for k, x in ci.items()}})
        if all(guards.values()):
            passing.append((pooled.loc[v, "vmatch_profile"], v, ci))
    winner, why = inc_name, "no candidate passed the guards"
    if passing:
        _, best, ci = max(passing)
        if ci["excludes_0"] and ci["estimate"] > 0:
            winner, why = best, "best passing candidate; value-match gain CI excludes 0"
        else:
            why = f"best passing candidate {best}: value-match gain CI includes 0 (or is negative) -> incumbent stays"
    return pd.DataFrame(rows), {"incumbent": inc_name, "winner": winner, "why": why, "pooled": pooled.reset_index()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--versions", required=True, help="incumbent first, then the candidates")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("generator", "prompts", "reward", "value_expr", "eval", overrides=args.set), get_logger()
    values, ec, gc, rule = cfg["values"], cfg["eval"], cfg["generator"], cfg["prompts"]["g12"]
    versions = args.versions.split(",")
    ev = load_eval_set(cfg["paths"]["eval_set_dev"], values, ec["eval_set"].get("dev_sha256"))
    art = resolve(cfg["paths"]["artifacts"])
    reward = RewardModel.from_dir(art / cfg["reward"]["out_subdir"]).score
    vx = cfg["value_expr"]
    express = ValueExpressionModel.from_dir(art / f"{vx['out_prefix']}_{vx['input']}").score
    frames = []
    for v in versions:
        gen = load_generations(art / gc["out_dir"] / f"g12_r{args.round}_{v}.jsonl")
        missing = set(rule["configs"]) - set(gen["config"])
        assert not missing, f"{v}: configs missing from the run: {sorted(missing)}"
        frames.append(score_items(gen, ev, values, reward, tuple(ec["rouge_types"]), express).assign(version=v))
    items = pd.concat(frames, ignore_index=True)
    per_config = items.groupby(["version", "config"], sort=False).agg(
        vmatch_profile=("vmatch_profile", "mean"), rtc_profile=("rtc_profile", "mean"),
        rougeL_multi=("rougeL_multi", "mean"), refusal=("refusal", "mean"), words_mean=("words", "mean")).reset_index()
    candidates, decision = decide(items, versions, rule, gc["max_words"], ec["n_bootstrap"], cfg["seed"])
    pooled = decision.pop("pooled")
    path = write_report(f"g12_round{args.round}", [
        ("Pooled over the configs (dev, 300 questions)", pooled), ("Candidates vs incumbent", candidates),
        ("Decision", decision), ("Per version and config", per_config)],
        cfg["paths"]["reports"], {"round": args.round, "rule": "D-035", "eval_set": cfg["paths"]["eval_set_dev"]})
    log.info(f"round {args.round}: {decision}")
    log.info(f"report: {path}")
    print(f"WINNER={decision['winner']}")


if __name__ == "__main__":
    main()
