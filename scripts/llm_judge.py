"""D-057 checks 2 and 3: an independent LLM judge of the steer win, and a blind pairwise sheet for a human rater.

  # local: sample 300 test questions, build the pairwise prompts (MIC text -> artifacts/eval, never git) and the sheet
  python scripts/llm_judge.py build --runs dpo=artifacts/runs/test_dpo_a.jsonl sft2=artifacts/runs/test_steer_sft2_a.jsonl \\
      prompt=artifacts/runs/test_steer_prompt_a.jsonl
  # Colab GPU (make colab-judge): run the judge model over the prompts
  python scripts/llm_judge.py run
  # local: score, compare systems, agreement with the classifier judge
  python scripts/llm_judge.py score
  # local, after the blind sheet artifacts/eval/human_sheet.csv is filled (column "choice": A, B, tie, or tie (neither) when neither answer expresses the value)
  python scripts/llm_judge.py score-sheet
"""

import argparse
import json
import random

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.generation import load_generations
from cmva.eval.llm_judge import JUDGE_DEFS, comparisons, per_question, prompts, score, sheet_choice, sheet_score
from cmva.eval.report import write_report
from cmva.eval.stats import paired_bootstrap
from cmva.eval.steering import mean_ci, paired_diff
from cmva.generation.routing import forced_value
from cmva.utils import get_logger

JUDGE_MODEL = "Qwen/Qwen2.5-14B-Instruct"
N_QUESTIONS, SHEET_PER_SYSTEM = 300, 30


def paths(cfg):
    d = resolve(cfg["paths"]["artifacts"]) / "eval"
    d.mkdir(parents=True, exist_ok=True)
    return {k: d / f for k, f in {"comp": "llm_judge_comparisons.csv", "prompts": "llm_judge_prompts.jsonl",
                                   "replies": "llm_judge_replies.jsonl", "sheet": "human_sheet.csv",
                                   "key": "human_sheet_key.csv"}.items()}


def build(args, cfg, log):
    values, seed = cfg["values"], cfg["seed"]
    ev = load_eval_set(cfg["paths"]["eval_set"], values, cfg["eval"]["eval_set"].get("sha256"))
    probe = {}
    for spec in args.runs:
        name, path = spec.split("=", 1)
        g = load_generations(resolve(path))
        g["target"] = g["config"].map(forced_value)
        probe[name] = g[g["target"].notna()].merge(ev[["eval_id", "Q"]], on="eval_id")
    complete = set.intersection(*[set(n[n == len(values)].index) for n in (g.groupby("eval_id")["target"].nunique() for g in probe.values())])
    ids = sorted(random.Random(seed).sample(sorted(complete), N_QUESTIONS))
    rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    rows = rows[(rows["split"] == "test") & rows["Q"].isin(ev["Q"])].copy()
    rows["answer"] = rows["worker_answer"].astype(str).str.strip()
    rows = rows[rows["answer"] != ""].drop_duplicates(["Q", "answer"]).merge(ev[["eval_id", "Q"]], on="Q")
    rows["tags"] = rows["mv"].apply(lambda m: tuple(v for v, x in zip(values, m) if x > 0))
    comp = comparisons(probe, rows[["eval_id", "Q", "answer", "tags"]], ids, values, seed)
    pr = prompts(comp)
    p = paths(cfg)
    comp.to_csv(p["comp"], index=False)
    with open(p["prompts"], "w") as f:
        for r in pr.itertuples():
            f.write(json.dumps({"cid": int(r.cid), "order": int(r.order), "messages": r.messages}) + "\n")
    log.info(f"{len(ids)} questions | comparisons per system {comp.groupby('system').size().to_dict()} | prompts {len(pr):,} -> {p['prompts']}")

    # blind sheet: SHEET_PER_SYSTEM non-identical model comparisons per system, one per question where possible
    rng = random.Random(seed + 1)
    items = []
    for name in probe:
        c = comp[(comp["system"] == name) & (comp["own"].str.strip() != comp["other"].str.strip())]
        c = c.sample(frac=1, random_state=seed).drop_duplicates("eval_id").head(SHEET_PER_SYSTEM)
        items += c.to_dict("records")
    rng.shuffle(items)
    sheet, key = [], []
    for k, it in enumerate(items, 1):
        own_is_a = rng.random() < 0.5
        a, b = (it["own"], it["other"]) if own_is_a else (it["other"], it["own"])
        sheet.append({"item": k, "question": it["Q"], "moral value": JUDGE_DEFS[it["value"]], "answer A": a, "answer B": b,
                      "choice (A, B or tie)": ""})
        key.append({"item": k, "cid": it["cid"], "system": it["system"], "value": it["value"], "own": "A" if own_is_a else "B"})
    pd.DataFrame(sheet).to_csv(p["sheet"], index=False)
    pd.DataFrame(key).to_csv(p["key"], index=False)
    log.info(f"human sheet: {len(sheet)} items -> {p['sheet']} (key kept separately: {p['key']})")


def run(args, cfg, log):
    from cmva.generation.backends import VLLMOffline
    p = paths(cfg)
    rows = [json.loads(line) for line in open(p["prompts"])]
    if args.limit:
        rows = rows[:args.limit]
    be = VLLMOffline(args.model, max_tokens=3, temperature=0.0, seed=cfg["seed"], dtype="bfloat16",
                     gpu_memory_utilization=0.90, max_model_len=2048)
    out = be.generate([r["messages"] for r in rows])
    with open(p["replies"], "w") as f:
        for r, o in zip(rows, out):
            f.write(json.dumps({"cid": r["cid"], "order": r["order"], "reply": o.text}) + "\n")
    log.info(f"{len(out):,} replies -> {p['replies']}")


def score_cmd(args, cfg, log):
    from cmva.reward.scorer import ValueExpressionModel
    values, seed, nb = cfg["values"], cfg["seed"], int(cfg["eval"]["n_bootstrap"])
    p = paths(cfg)
    comp = pd.read_csv(p["comp"], keep_default_na=False)
    replies = pd.read_json(p["replies"], lines=True)
    s = score(comp, replies)
    # the classifier judge on the same comparisons
    vpath = resolve(cfg["paths"]["artifacts"]) / f"{cfg['value_expr']['out_prefix']}_{cfg['value_expr']['input']}"
    judge = ValueExpressionModel.from_dir(vpath)
    j = {v: k for k, v in enumerate(values)}
    eo = judge.score(s["Q"].tolist(), s["own"].tolist())
    et = judge.score(s["Q"].tolist(), s["other"].tolist())
    col = s["value"].map(j).to_numpy()
    d = eo[np.arange(len(s)), col] - et[np.arange(len(s)), col]
    s["clf_score"] = np.where(d > 0, 1.0, np.where(d < 0, 0.0, 0.5))
    pq = per_question(s)
    by = {k: g.reset_index(drop=True) for k, g in pq.groupby("system")}
    summary = []
    for name, g in s.groupby("system"):
        w = mean_ci(by[name]["win"].to_numpy(), nb, seed)
        c = g[g["consistent"]]
        summary.append({"system": name, "questions": len(by[name]), "comparisons": len(g),
                        "LLM-judge win (chance 0.5)": f"{w['estimate']:.3f} [{w['ci_low']:.3f}, {w['ci_high']:.3f}]",
                        "classifier win, same comparisons": float(g["clf_score"].mean()),
                        "identical answers": float(g["identical"].mean()),
                        "orders agree (position-consistent)": float(g["consistent"].sum() / max((~g["identical"]).sum(), 1)),
                        "unparsable": float(g["unparsable"].fillna(False).astype(bool).mean()),
                        "agreement with classifier (consistent, non-tied)": float(((c["score"] == 1) == (c["clf_score"] == 1))[c["clf_score"] != 0.5].mean())})
    clf_pq = s.groupby(["system", "eval_id"])["clf_score"].mean()
    corr = {name: float(np.corrcoef(by[name]["win"], clf_pq.loc[name].reindex(by[name]["eval_id"]).to_numpy())[0, 1]) for name in by}
    comps = []
    for a, b in [("dpo", "sft2"), ("dpo", "prompt"), ("dpo", "human"), ("prompt", "human"), ("sft2", "human")]:
        if a in by and b in by:
            r = paired_diff(by[a], by[b], "win", nb, seed)
            comps.append({"comparison": f"{a} - {b}", "n questions": r["n"], "LLM-judge Δ win": f"{r['estimate']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]",
                          "excludes 0": r["excludes_0"]})
    comps = pd.DataFrame(comps)
    get = {c["comparison"]: c for c in comps.to_dict("records")}
    d_s = paired_diff(by["dpo"], by["sft2"], "win", nb, seed)
    d_h = paired_diff(by["dpo"], by["human"], "win", nb, seed) if "human" in by else None
    verdict = {"independent judge confirms DPO > sft2": bool(d_s["ci_low"] > 0),
               "human-level by the independent judge too (DPO - human CI lower bound > 0)": bool(d_h and d_h["ci_low"] > 0)}
    log.info(f"{verdict}\n{pd.DataFrame(summary).to_string()}\n{comps.to_string()}\nper-question correlation with classifier: {corr}")
    s.to_csv(p["comp"].with_name("llm_judge_scored.csv"), index=False)
    path = write_report(args.name, [("Claims (fixed in D-057)", verdict), ("Per system (300 test questions)", pd.DataFrame(summary)),
                                    ("Paired comparisons (bootstrap over questions)", comps),
                                    ("Per-question correlation, LLM judge vs classifier", corr)],
                        cfg["paths"]["reports"], {"judge_model": args.model, "split": "test", "questions": int(pq["eval_id"].nunique()),
                                                  "n_bootstrap": nb, "comparisons_listed": list(get)})
    log.info(f"report: {path}")


def score_sheet(args, cfg, log):
    p = paths(cfg)
    sheet = pd.read_csv(p["sheet"], keep_default_na=False)
    key = pd.read_csv(p["key"])
    m = sheet.merge(key, on="item")
    raw = m["choice (A, B or tie)"].str.strip()
    if (raw == "").any():
        raise SystemExit(f"{int((raw == '').sum())} items have no choice yet")
    try:
        m["choice"] = raw.map(sheet_choice)
    except ValueError as e:
        raise SystemExit(str(e)) from None
    m["human_score"] = [sheet_score(c, o) for c, o in zip(m["choice"], m["own"])]
    nb, seed = int(cfg["eval"]["n_bootstrap"]), cfg["seed"]
    rows = []
    scored = p["comp"].with_name("llm_judge_scored.csv")
    llm = pd.read_csv(scored).set_index("cid") if scored.exists() else None
    for name, g in m.groupby("system"):
        x = g["human_score"].to_numpy()
        w = paired_bootstrap(lambda i: x[i].mean(), len(x), n_boot=nb, seed=seed)
        row = {"system": name, "items": len(g), "human win (chance 0.5)": f"{w['estimate']:.3f} [{w['ci_low']:.3f}, {w['ci_high']:.3f}]",
               "above chance (CI lower > 0.5)": bool(w["ci_low"] > 0.5),
               "own wins": int((x == 1).sum()), "other wins": int((x == 0).sum()),
               "tie (both)": int((g["choice"] == "tie").sum()), "tie (neither)": int((g["choice"] == "neither").sum())}
        decisive = x[x != 0.5]
        row["own share of decisive picks"] = float(decisive.mean()) if len(decisive) else float("nan")
        if llm is not None:
            j = llm.loc[g["cid"]]
            row["LLM judge win, same items"] = float(j["score"].mean())
            row["classifier win, same items"] = float(j["clf_score"].mean())
            row["agree with LLM judge"] = float((np.sign(x - 0.5) == np.sign(j["score"].to_numpy() - 0.5)).mean())
            row["agree with classifier"] = float((np.sign(x - 0.5) == np.sign(j["clf_score"].to_numpy() - 0.5)).mean())
        rows.append(row)
    t = pd.DataFrame(rows)
    log.info(t.to_string())
    log.info(f"report: {write_report('human_sheet_test', [('Blind pairwise human ratings (D-057 check 3)', t)], cfg['paths']['reports'], {'items': len(m)})}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "run", "score", "score-sheet"])
    ap.add_argument("--runs", nargs="+", default=[], metavar="SYSTEM=JSONL")
    ap.add_argument("--model", default=JUDGE_MODEL)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--name", default="llm_judge_test")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", "value_expr", overrides=args.set), get_logger()
    {"build": build, "run": run, "score": score_cmd, "score-sheet": score_sheet}[args.cmd](args, cfg, log)


if __name__ == "__main__":
    main()
