"""Generator pilot (D-031): score the pilot runs on dev and apply the selection rule that was fixed before the pilot.

  python scripts/pilot_select.py            # -> reports/generator_pilot.md

Reads artifacts/runs/pilot_<run>_<version>.jsonl (made by scripts/generate.py on the GPU VM). The rule:
1. prompt version: v1 replaces v0 if its pooled refusal rate is lower and its pooled value match is not lower by
   more than `prompt_vmatch_tolerance`;
2. exclude a model that did not run, or whose refusal / over-length / empty / thinking shares exceed the limits;
3. pick the highest value match averaged over the configs; if the paired-bootstrap CI against the runner-up
   includes 0, the lower refusal rate wins, then the lower latency p50. rᵀc is reported, not used (D-030).
"""

import argparse
from pathlib import Path

import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.eval.generation import has_thinking, load_generations, score_items
from cmva.eval.report import write_report
from cmva.eval.stats import mean_diff_ci
from cmva.reward.scorer import RewardModel, ValueExpressionModel
from cmva.utils import get_logger


def per_run_table(items: pd.DataFrame, max_words: int) -> pd.DataFrame:
    over = f"over_{max_words}_words"
    g = items.assign(**{over: items["words"] > max_words, "empty": items["words"] == 0}).groupby(
        ["run", "version", "config"], sort=False)
    return pd.DataFrame({
        "generator": g["generator"].first(), "n": g.size(), "refusal": g["refusal"].mean(),
        "ai_deflection": g["ai_deflection"].mean(), over: g[over].mean(), "empty": g["empty"].mean(),
        "thinking": g["thinking"].mean(), "words_mean": g["words"].mean(), "vmatch_profile": g["vmatch_profile"].mean(),
        "rtc_profile": g["rtc_profile"].mean(), "rougeL_multi": g["rougeL_multi"].mean(),
        "latency_p50": g["latency_s"].median()}).reset_index()


def choose_version(items: pd.DataFrame, versions: list[str], tol: float) -> tuple[str, pd.DataFrame]:
    pooled = items.groupby("version").agg(refusal=("refusal", "mean"), vmatch_profile=("vmatch_profile", "mean"),
                                          rtc_profile=("rtc_profile", "mean"), answers=("refusal", "size")).reindex(versions)
    base, new = versions[0], versions[-1]
    better = (pooled.loc[new, "refusal"] < pooled.loc[base, "refusal"]
              and pooled.loc[new, "vmatch_profile"] >= pooled.loc[base, "vmatch_profile"] - tol)
    return (new if better else base), pooled.reset_index()


def exclusions(table: pd.DataFrame, runs: list[str], version: str, pc: dict, max_words: int) -> dict[str, str]:
    out = {}
    for run in runs:
        t = table[(table["run"] == run) & (table["version"] == version)]
        if t.empty:
            out[run] = "did not run"
            continue
        w = t["n"] / t["n"].sum()
        checks = {"refusal": pc["max_refusal"], f"over_{max_words}_words": pc["max_over_words"],
                  "empty": pc["max_empty"], "thinking": pc["max_thinking"]}
        bad = [f"{k} {float((t[k] * w).sum()):.2f} > {lim}" for k, lim in checks.items() if float((t[k] * w).sum()) > lim]
        if bad:
            out[run] = "; ".join(bad)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("generator", "reward", "value_expr", "eval", overrides=args.set), get_logger()
    values, gc, ec = cfg["values"], cfg["generator"], cfg["eval"]
    pc, max_words = gc["pilot"], gc["max_words"]
    ev = load_eval_set(cfg["paths"]["eval_set_dev"], values, ec["eval_set"].get("dev_sha256"))
    art = resolve(cfg["paths"]["artifacts"])
    reward = RewardModel.from_dir(art / cfg["reward"]["out_subdir"]).score
    vx = cfg["value_expr"]
    express = ValueExpressionModel.from_dir(art / f"{vx['out_prefix']}_{vx['input']}").score

    frames = []
    for run in pc["runs"]:
        for version in pc["versions"]:
            path = art / gc["out_dir"] / f"pilot_{run}_{version}.jsonl"
            if not Path(path).exists():
                log.warning(f"missing {path}")
                continue
            gen = load_generations(path)
            if "generator" not in gen.columns:
                gen["generator"] = run
            it = score_items(gen, ev, values, reward, tuple(ec["rouge_types"]), express)
            frames.append(it.assign(run=run, version=version, thinking=it["response"].map(has_thinking)))
    assert frames, "no pilot runs found"
    items = pd.concat(frames, ignore_index=True)
    table = per_run_table(items, max_words)

    version, pooled = choose_version(items, pc["versions"], pc["prompt_vmatch_tolerance"])
    excluded = exclusions(table, pc["runs"], version, pc, max_words)
    sel = items[(items["version"] == version) & ~items["run"].isin(list(excluded))]
    ranking = (sel.groupby("run").agg(generator=("generator", "first"), vmatch_profile=("vmatch_profile", "mean"),
                                      refusal=("refusal", "mean"), ai_deflection=("ai_deflection", "mean"),
                                      rtc_profile=("rtc_profile", "mean"),
                                      latency_p50=("latency_s", "median"))
               .sort_values("vmatch_profile", ascending=False).reset_index())
    decision = {"prompt_version": version, "excluded": excluded or "none"}
    if len(ranking) == 0:
        decision["chosen"] = "none: every model was excluded"
    elif len(ranking) == 1:
        decision["chosen"] = ranking.loc[0, "generator"]
    else:
        top, second = ranking.loc[0, "run"], ranking.loc[1, "run"]
        per_item = sel.groupby(["run", "eval_id"])["vmatch_profile"].mean().unstack(0)   # mean over configs, per question
        res = mean_diff_ci(per_item[top].values, per_item[second].values, n_boot=ec["n_bootstrap"], seed=cfg["seed"])
        decision["top_minus_runner_up_vmatch"] = {k: round(v, 3) if isinstance(v, float) else v for k, v in res.items()}
        if res["excludes_0"]:
            decision["chosen"], decision["why"] = ranking.loc[0, "generator"], "highest value match; CI excludes 0"
        else:
            pair = ranking.iloc[:2].sort_values(["refusal", "latency_p50"])
            decision["chosen"] = pair.iloc[0]["generator"]
            decision["why"] = "top two within CI -> lower refusal rate, then lower latency p50"
    sensitivity = []
    for v in pc["versions"]:                       # what the rule would do had each prompt version been chosen
        exc_v = exclusions(table, pc["runs"], v, pc, max_words)
        per = items[items["version"] == v].groupby(["run", "eval_id"])["vmatch_profile"].mean().unstack(0)
        runs = [r for r in pc["runs"] if r in per.columns]
        for i, a in enumerate(runs):
            for b in runs[i + 1:]:
                r = mean_diff_ci(per[a].values, per[b].values, n_boot=ec["n_bootstrap"], seed=cfg["seed"])
                sensitivity.append({"if_prompt": v, "excluded_under_rule": ", ".join(exc_v) or "none",
                                    "comparison": f"{a} − {b}", "vmatch_diff": r["estimate"], "ci_low": r["ci_low"],
                                    "ci_high": r["ci_high"], "excludes_0": r["excludes_0"]})
    deflect = (items.groupby(["run", "ai_deflection"])["vmatch_profile"].agg(["mean", "size"])
               .rename(columns={"mean": "vmatch_profile", "size": "answers"}).reset_index())
    sections = [("Per model, prompt version and config (dev, first 50 items)", table),
                ("Prompt version, pooled over models and configs", pooled),
                ("Ranking with the chosen prompt version (value match = mean over configs)", ranking),
                ("Decision", decision),
                ("Sensitivity: the rule under each prompt version, with paired-bootstrap CIs between models", pd.DataFrame(sensitivity)),
                ("Value match of AI-persona deflections vs other answers (descriptive)", deflect)]
    path = write_report("generator_pilot", sections, cfg["paths"]["reports"],
                        {"eval_set": cfg["paths"]["eval_set_dev"], "rule": "D-031", "items": int(items["eval_id"].nunique())})
    log.info(f"decision: {decision}")
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
