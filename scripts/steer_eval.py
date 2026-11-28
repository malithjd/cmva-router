"""D-053 — score the steerability probe and apply the go/no-go rule fixed before the run (dev only).

Each run file holds F_<v> (one call, forced single value) and/or A1F_<v> (6-call aggregator, one-hot profile)
generations for the dev eval set. Each (run, family) pair is one system, e.g. prompt:F, prompt:A1F, sft2:F.

  python scripts/steer_eval.py --runs prompt=artifacts/runs/dev_steer_prompt.jsonl sft2=artifacts/runs/dev_steer_sft2.jsonl \\
      --sft sft2:F --prompt prompt:F --name steer_probe_dev
"""

import argparse

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.generation import is_refusal, load_generations
from cmva.eval.report import write_report
from cmva.eval.steering import human_per_question, lexical_share, mean_ci, paired_diff, per_question, verdict, win_unnamed
from cmva.generation.routing import forced_value
from cmva.reward.scorer import ValueExpressionModel
from cmva.utils import get_logger


def ci_cell(r: dict) -> str:
    return f"{r['estimate']:.3f} [{r['ci_low']:.3f}, {r['ci_high']:.3f}]"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="+", required=True, metavar="NAME=JSONL")
    ap.add_argument("--sft", default="sft2:F", help="system under test for the go/no-go rule")
    ap.add_argument("--prompt", default="prompt:F", help="prompt-based one-call system for the go/no-go rule")
    ap.add_argument("--name", default="steer_probe_dev")
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", "value_expr", overrides=args.set), get_logger()
    values, ec, seed = cfg["values"], cfg["eval"], cfg["seed"]
    nb = int(ec["n_bootstrap"])
    ev = (load_eval_set(cfg["paths"]["eval_set_dev"], values, ec["eval_set"].get("dev_sha256")) if args.split == "dev"
          else load_eval_set(cfg["paths"]["eval_set"], values, ec["eval_set"].get("sha256")))
    vpath = resolve(cfg["paths"]["artifacts"]) / f"{cfg['value_expr']['out_prefix']}_{cfg['value_expr']['input']}"
    judge = ValueExpressionModel.from_dir(vpath)

    systems, items_all = {}, []
    for spec in args.runs:
        run, path = spec.split("=", 1)
        gen = load_generations(resolve(path))
        gen["target"] = gen["config"].map(forced_value)
        gen = gen[gen["target"].notna()].merge(ev[["eval_id", "Q"]], on="eval_id", validate="many_to_one")
        gen["family"] = np.where(gen["config"].str.startswith("A1F_"), "A1F", "F")
        E = judge.score(gen["Q"].tolist(), gen["response"].tolist())
        for j, v in enumerate(values):
            gen[f"e_{v}"] = E[:, j]
        for fam, g in gen.groupby("family"):
            systems[f"{run}:{fam}"] = g.reset_index(drop=True)
            items_all.append(g.assign(system=f"{run}:{fam}"))
        log.info(f"{run}: {len(gen)} probe answers scored ({sorted(gen['family'].unique())})")

    # Human counterfactual reference on the same dev questions (D-027 specificity, per question)
    rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    rows = rows[(rows["split"] == args.split) & rows["Q"].isin(ev["Q"])].copy()
    rows["answer"] = rows["worker_answer"].astype(str).str.strip()
    rows = rows[rows["answer"] != ""].drop_duplicates(["Q", "answer"])
    rows = rows.merge(ev[["eval_id", "Q"]], on="Q")
    Eh = judge.score(rows["Q"].tolist(), rows["answer"].tolist())
    Yh = np.stack(rows["mv"].to_numpy()) > 0
    human = human_per_question(Eh, Yh.astype(int), rows["Q"], rows["eval_id"])

    pq = {s: per_question(g, values) for s, g in systems.items()}
    summary = []
    for s, t in pq.items():
        g = systems[s]
        summary.append({"system": s, "questions": len(t), "win (chance 0.5)": ci_cell(mean_ci(t["win"], nb, seed)),
                        "gap": ci_cell(mean_ci(t["gap"], nb, seed)), "top1 (chance 0.2)": float(t["top1"].mean()),
                        "identical answer pairs": float(t["same"].mean()), "mean pairwise ROUGE-L": float(t["rougeL"].mean()),
                        "names the value": lexical_share(g, values), "win, unnamed answers": win_unnamed(g, values), "words": float(g["response"].str.split().str.len().mean()),
                        "refusals": float(g["response"].map(is_refusal).mean())})
    hum = mean_ci(human["win"], nb, seed)
    summary.append({"system": "human revisions (tagged v vs not)", "questions": len(human), "win (chance 0.5)": ci_cell(hum)})
    per_value = pd.DataFrame([{"system": s, **{v: float(t[f"win_{v}"].mean()) for v in values}} for s, t in pq.items()])

    comps = []
    names = list(pq)
    for a, b in [(args.sft, args.prompt), *[(x, y) for x in names for y in names if x < y and {x, y} != {args.sft, args.prompt}]]:
        if a in pq and b in pq:
            comps.append({"comparison": f"{a} - {b}", "metric": "win", **paired_diff(pq[a], pq[b], "win", nb, seed)})
    for s in names:
        comps.append({"comparison": f"{s} - human", "metric": "win", **paired_diff(pq[s], human, "win", nb, seed)})
    comps = pd.DataFrame(comps)

    sp = paired_diff(pq[args.sft], pq[args.prompt], "win", nb, seed)
    v = verdict(sp, mean_ci(pq[args.sft]["win"], nb, seed), hum)
    log.info(f"VERDICT: {v} | {args.sft} - {args.prompt} win {ci_cell(sp)} | human {ci_cell(hum)}")
    out = resolve(cfg["paths"]["artifacts"]) / "eval"            # MIC text stays out of git (CLAUDE.md rule 5)
    out.mkdir(parents=True, exist_ok=True)
    pd.concat(items_all).to_csv(out / f"{args.name}_items.csv", index=False)
    path = write_report(args.name, [("Verdict (rule fixed in D-053)", {"verdict": v, "sft_minus_prompt_win": sp, "human_win": hum}),
                                    (f"Steerability per system ({args.split})", pd.DataFrame(summary)),
                                    ("Win rate per forced value", per_value),
                                    ("Paired comparisons (bootstrap over questions)", comps)],
                        cfg["paths"]["reports"], {"split": args.split, "items": len(ev), "judge": str(vpath.name), "n_bootstrap": nb})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
