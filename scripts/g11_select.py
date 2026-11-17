"""G11 retriever choice (D-036): B5 with TF-IDF vs sentence-encoder retrieval on dev, same guards as G12.

  python scripts/g11_select.py        # reads artifacts/runs/g11_{tfidf,encoder}.jsonl -> reports/g11_retriever.md

The encoder replaces TF-IDF only if its B5 value-match gain has a paired 95% CI that excludes 0 (resampled by
question) and it passes the guards. B5 - B4 per retriever is reported, not used for the choice.
"""

import argparse

import pandas as pd
from g12_select import clustered_diff_ci, decide

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.eval.generation import load_generations, score_items
from cmva.eval.report import write_report
from cmva.reward.scorer import RewardModel, ValueExpressionModel
from cmva.utils import get_logger

METHODS = ["tfidf", "encoder"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("generator", "prompts", "reward", "value_expr", "eval", overrides=args.set), get_logger()
    values, ec, gc, rule = cfg["values"], cfg["eval"], cfg["generator"], cfg["prompts"]["g12"]
    ev = load_eval_set(cfg["paths"]["eval_set_dev"], values, ec["eval_set"].get("dev_sha256"))
    art = resolve(cfg["paths"]["artifacts"])
    reward = RewardModel.from_dir(art / cfg["reward"]["out_subdir"]).score
    vx = cfg["value_expr"]
    express = ValueExpressionModel.from_dir(art / f"{vx['out_prefix']}_{vx['input']}").score
    items = pd.concat([score_items(load_generations(art / gc["out_dir"] / f"g11_{m}.jsonl"), ev, values, reward,
                                   tuple(ec["rouge_types"]), express).assign(version=m) for m in METHODS], ignore_index=True)
    b5 = items[items["config"] == "B5_router_g17_rag"]
    candidates, decision = decide(b5, METHODS, rule, gc["max_words"], ec["n_bootstrap"], cfg["seed"])
    pooled = decision.pop("pooled")
    vs_b4 = []
    for m in METHODS:
        x = items[items["version"] == m]
        r = clustered_diff_ci(x[x["config"] == "B5_router_g17_rag"].assign(config="x"),
                              x[x["config"] == "B4_router_g17"].assign(config="x"), "vmatch_profile", ec["n_bootstrap"], cfg["seed"])
        vs_b4.append({"retriever": m, **{f"B5 − B4 {k}": v for k, v in r.items()}})
    path = write_report("g11_retriever", [("B5 per retriever (dev, 300 questions)", pooled),
                                          ("Encoder vs TF-IDF", candidates), ("Decision", decision),
                                          ("B5 − B4 on value match, per retriever (reported, not used)", pd.DataFrame(vs_b4))],
                        cfg["paths"]["reports"], {"rule": "D-036", "prompt_version": cfg["prompts"]["version"]})
    log.info(f"decision: {decision}")
    log.info(f"report: {path}")
    print(f"RETRIEVER={decision['winner']}")


if __name__ == "__main__":
    main()
