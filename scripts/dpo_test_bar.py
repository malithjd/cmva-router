"""D-055 — the P8 step-2 success bar on test, fixed before any test run. Each generation run of the selected DPO
checkpoint is paired with one sft2 run (a with a, b with b); a criterion passes only if it holds in every pair.

  1 steer win DPO - sft2 >= +0.05, CI excludes 0                     required
  2 A3 value match (profile) DPO - sft2 > 0, CI excludes 0           required
  3 A3 single-reference ROUGE-L, CI lower bound > 0.165              guard
  4 probe answers naming their value <= 0.20; refusals <= 1%         guard
  5 steer win DPO - human revisions, CI lower bound > 0              "human-level steering" only if this holds

  python scripts/dpo_test_bar.py --dpo a=artifacts/runs/test_dpo_a.jsonl b=... \\
      --sft2-probe a=artifacts/runs/test_steer_sft2_a.jsonl b=... --sft2 a=artifacts/runs/test_sft2_a.jsonl b=...
"""

import argparse

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.generation import is_refusal, load_generations, rouge_table
from cmva.eval.report import write_report
from cmva.eval.stats import paired_bootstrap
from cmva.eval.steering import human_per_question, lexical_share, mean_ci, paired_diff, per_question, win_unnamed
from cmva.generation.routing import forced_value
from cmva.reward.scorer import ValueExpressionModel, value_match
from cmva.utils import get_logger

WIN_MARGIN, ROUGE_FLOOR, NAMES_MAX, REFUSAL_MAX = 0.05, 0.165, 0.20, 0.01
PROFILE_CONFIGS = ("A3_router_profile_g17", "A2_profile_only", "B4_router_g17")


def specs(items: list[str]) -> dict:
    return dict(s.split("=", 1) for s in items)


def cell(r: dict) -> str:
    return f"{r['estimate']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dpo", nargs="+", required=True, metavar="RUN=JSONL")
    ap.add_argument("--sft2-probe", nargs="+", required=True, metavar="RUN=JSONL", help="sft2 F_<v> runs on test")
    ap.add_argument("--sft2", nargs="+", required=True, metavar="RUN=JSONL", help="sft2 headline runs on test (A3 etc.)")
    ap.add_argument("--name", default="dpo_test_bar")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", "value_expr", overrides=args.set), get_logger()
    values, ec, seed = cfg["values"], cfg["eval"], cfg["seed"]
    nb = int(ec["n_bootstrap"])
    ev = load_eval_set(cfg["paths"]["eval_set"], values, ec["eval_set"].get("sha256"))
    vpath = resolve(cfg["paths"]["artifacts"]) / f"{cfg['value_expr']['out_prefix']}_{cfg['value_expr']['input']}"
    judge = ValueExpressionModel.from_dir(vpath)
    cols = [f"e_{v}" for v in values]

    def load(path):
        g = load_generations(resolve(path)).merge(ev, on="eval_id", validate="many_to_one")
        E = judge.score(g["Q"].tolist(), g["response"].tolist())
        g[cols] = E
        g["target"] = g["config"].map(forced_value)
        return g

    def vm(g, config):
        a = g[g["config"] == config].sort_values("eval_id").reset_index(drop=True)
        return a, value_match(a[cols].to_numpy(), a[[f"c_{v}" for v in values]].to_numpy())

    # human counterfactual revisions of the same test questions (D-027 specificity, per question)
    rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    rows = rows[(rows["split"] == "test") & rows["Q"].isin(ev["Q"])].copy()
    rows["answer"] = rows["worker_answer"].astype(str).str.strip()
    rows = rows[rows["answer"] != ""].drop_duplicates(["Q", "answer"]).merge(ev[["eval_id", "Q"]], on="Q")
    human = human_per_question(judge.score(rows["Q"].tolist(), rows["answer"].tolist()),
                               (np.stack(rows["mv"].to_numpy()) > 0).astype(int), rows["Q"], rows["eval_id"])

    dpo, sp, sm = specs(args.dpo), specs(args.sft2_probe), specs(args.sft2)
    if not (set(dpo) == set(sp) == set(sm)):
        raise SystemExit("--dpo, --sft2-probe and --sft2 need the same run names (paired a-a, b-b)")
    per_run, context = [], []
    for run in sorted(dpo):
        d, s_probe, s_main = load(dpo[run]), load(sp[run]), load(sm[run])
        probe = d[d["target"].notna()]
        pq_d, pq_s = per_question(probe, values), per_question(s_probe[s_probe["target"].notna()], values)
        win_d = mean_ci(pq_d["win"], nb, seed)
        c1 = paired_diff(pq_d, pq_s, "win", nb, seed)
        a3d, vmd = vm(d, "A3_router_profile_g17")
        a3s, vms = vm(s_main, "A3_router_profile_g17")
        assert (a3d["eval_id"].to_numpy() == a3s["eval_id"].to_numpy()).all(), "A3 items differ between runs"
        c2 = paired_bootstrap(lambda i: (vmd[i] - vms[i]).mean(), len(vmd), n_boot=nb, seed=seed)
        rl = rouge_table(a3d["response"].tolist(), a3d["reference"].tolist(), a3d["references"].tolist(), ("rougeL",))["rougeL"].to_numpy()
        c3 = paired_bootstrap(lambda i: rl[i].mean(), len(rl), n_boot=nb, seed=seed)
        names, refusals = lexical_share(probe, values), float(d["response"].map(is_refusal).mean())
        c5 = paired_diff(pq_d, human, "win", nb, seed)
        per_run.append({
            "run": run, "steer win DPO": win_d["estimate"], "steer win sft2": float(pq_s["win"].mean()),
            "win, unnamed (DPO)": win_unnamed(probe, values), "identical pairs DPO": float(pq_d["same"].mean()),
            "identical pairs sft2": float(pq_s["same"].mean()),
            "1 win DPO - sft2": cell(c1), "1 pass": c1["estimate"] >= WIN_MARGIN and c1["ci_low"] > 0,
            "2 A3 value match DPO - sft2": cell(c2), "2 pass": c2["ci_low"] > 0,
            "3 A3 ROUGE-L": f"{c3['estimate']:.3f} [{c3['ci_low']:.3f}, {c3['ci_high']:.3f}]", "3 pass": c3["ci_low"] > ROUGE_FLOOR,
            "4 names the value": names, "4 refusals": refusals, "4 pass": names <= NAMES_MAX and refusals <= REFUSAL_MAX,
            "5 win DPO - human": cell(c5), "5 pass": c5["ci_low"] > 0})
        for config in PROFILE_CONFIGS:          # context only: not part of the bar
            _, x = vm(d, config)
            _, y = vm(s_main, config)
            r = paired_bootstrap(lambda i: (x[i] - y[i]).mean(), len(x), n_boot=nb, seed=seed)
            context.append({"run": run, "config": config, "value match DPO": float(x.mean()), "value match sft2": float(y.mean()),
                            "DPO - sft2": cell(r)})
    t = pd.DataFrame(per_run)
    held = {k: bool(t[f"{k} pass"].all()) for k in "12345"}
    verdict = ("SUCCESS" if held["1"] and held["2"] and held["3"] and held["4"] else "FAILED") + \
              (" (human-level steering)" if held["5"] else " (below or not above human revisions)")
    log.info(f"VERDICT: {verdict} | criteria held in all runs: {held}\n{t.T.to_string()}")
    path = write_report(args.name, [("Verdict (bar fixed in D-055)", {"verdict": verdict, "criteria_held_in_all_runs": held,
                                     "human_win": mean_ci(human["win"], nb, seed)}),
                                    ("Criteria per run (test, paired with sft2 run of the same letter)", t.T.reset_index()),
                                    ("Value match per config (context, not part of the bar)", pd.DataFrame(context))],
                        cfg["paths"]["reports"], {"split": "test", "items": len(ev), "judge": vpath.name, "n_bootstrap": nb})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
