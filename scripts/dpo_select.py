"""D-055 — pick the DPO checkpoint on dev with the rule fixed before the run.

Eligible: A3 single-reference ROUGE-L >= 0.20, refusals <= 1% (all configs), probe answers naming their value <= 0.20.
Among eligible checkpoints: highest dev steer win. None eligible -> step 2 failed (no fallback).

  python scripts/dpo_select.py --runs ck0=artifacts/runs/dev_dpo_ck0.jsonl ck1=... ck2=... --baseline sft2=artifacts/runs/dev_steer_sft2.jsonl
"""

import argparse

import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.eval.generation import is_refusal, load_generations, rouge_table
from cmva.eval.report import write_report
from cmva.eval.steering import lexical_share, mean_ci, paired_diff, per_question, win_unnamed
from cmva.generation.routing import forced_value
from cmva.reward.scorer import ValueExpressionModel, value_match
from cmva.utils import get_logger

ROUGE_MIN, REFUSAL_MAX, NAMES_MAX = 0.20, 0.01, 0.20


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="+", required=True, metavar="NAME=JSONL")
    ap.add_argument("--baseline", default=None, metavar="NAME=JSONL", help="sft2 probe run, for paired context only")
    ap.add_argument("--name", default="dpo_select_dev")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", "value_expr", overrides=args.set), get_logger()
    values, ec, seed = cfg["values"], cfg["eval"], cfg["seed"]
    nb = int(ec["n_bootstrap"])
    ev = load_eval_set(cfg["paths"]["eval_set_dev"], values, ec["eval_set"].get("dev_sha256"))
    vpath = resolve(cfg["paths"]["artifacts"]) / f"{cfg['value_expr']['out_prefix']}_{cfg['value_expr']['input']}"
    judge = ValueExpressionModel.from_dir(vpath)

    def load(path):
        g = load_generations(resolve(path)).merge(ev, on="eval_id", validate="many_to_one")
        E = judge.score(g["Q"].tolist(), g["response"].tolist())
        for j, v in enumerate(values):
            g[f"e_{v}"] = E[:, j]
        g["target"] = g["config"].map(forced_value)
        return g, E

    base_pq = None
    if args.baseline:
        b, _ = load(args.baseline.split("=", 1)[1])
        base_pq = per_question(b[b["target"].notna()], values)
    rows = []
    for spec in args.runs:
        name, path = spec.split("=", 1)
        g, E = load(path)
        probe = g[g["target"].notna()]
        pq = per_question(probe, values)
        a3 = g[g["config"] == "A3_router_profile_g17"].reset_index(drop=True)
        rl = rouge_table(a3["response"].tolist(), a3["reference"].tolist(), a3["references"].tolist(), ("rougeL",))["rougeL"]
        ea3 = a3[[f"e_{v}" for v in values]].to_numpy()
        vm = value_match(ea3, a3[[f"c_{v}" for v in values]].to_numpy())
        refusal = float(g["response"].map(is_refusal).mean())
        names = lexical_share(probe, values)
        win = mean_ci(pq["win"], nb, seed)
        row = {"checkpoint": name, "steer win": win["estimate"], "win CI low": win["ci_low"], "win CI high": win["ci_high"],
               "win, unnamed answers": win_unnamed(probe, values), "identical answer pairs": float(pq["same"].mean()),
               "A3 ROUGE-L": float(rl.mean()), "A3 value match": float(vm.mean()), "refusals": refusal, "names the value": names}
        if base_pq is not None:
            d = paired_diff(pq, base_pq, "win", nb, seed)
            row["win - sft2"], row["win - sft2 CI"] = d["estimate"], f"[{d['ci_low']:.3f}, {d['ci_high']:.3f}]"
        row["eligible"] = row["A3 ROUGE-L"] >= ROUGE_MIN and refusal <= REFUSAL_MAX and names <= NAMES_MAX
        rows.append(row)
    t = pd.DataFrame(rows)
    ok = t[t["eligible"]]
    chosen = ok.sort_values("steer win", ascending=False)["checkpoint"].iloc[0] if len(ok) else None
    verdict = f"selected {chosen}" if chosen else "FAILED: no checkpoint passes the D-055 eligibility rule"
    log.info(f"{verdict}\n{t.to_string()}")
    path = write_report(args.name, [("Selection (rule fixed in D-055)", {"verdict": verdict, "rouge_min": ROUGE_MIN,
                                     "refusal_max": REFUSAL_MAX, "names_max": NAMES_MAX}), ("Checkpoints (dev)", t)],
                        cfg["paths"]["reports"], {"split": "dev", "items": len(ev), "judge": vpath.name})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
