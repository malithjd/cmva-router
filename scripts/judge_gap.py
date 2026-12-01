"""D-060 (post hoc): circular evaluation check. The MIC-trained classifier and the DPO generator learned from the same
MIC revisions. If the classifier rewards MIC-specific cues, its steer win should exceed the independent LLM judge's
by more for DPO than for a system that never saw MIC (prompting).

Per question q and system s: gap = classifier win - LLM-judge win, both on the same 20 pairwise comparisons.
Reported: mean gap per system, and paired differences of the gap between systems (questions are the resampling unit).

  python scripts/judge_gap.py      # reads artifacts/eval/llm_judge_scored.csv (written by llm_judge.py score)
"""

import argparse

import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.eval.report import write_report
from cmva.eval.steering import mean_ci, paired_diff
from cmva.utils import get_logger

PAIRS = (("dpo", "prompt"), ("dpo", "sft2"), ("sft2", "prompt"))


def gaps(scored: pd.DataFrame) -> pd.DataFrame:
    """Per (system, question): classifier win, LLM-judge win and their gap (model systems only)."""
    s = scored[scored["system"] != "human"]
    g = s.groupby(["system", "eval_id"], as_index=False)[["clf_score", "score"]].mean()
    return g.rename(columns={"clf_score": "clf", "score": "llm"}).assign(gap=lambda d: d["clf"] - d["llm"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="judge_gap_test")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", overrides=args.set), get_logger()
    nb, seed = int(cfg["eval"]["n_bootstrap"]), cfg["seed"]
    g = gaps(pd.read_csv(resolve(cfg["paths"]["artifacts"]) / "eval" / "llm_judge_scored.csv"))
    rows = []
    for name, d in g.groupby("system"):
        c = mean_ci(d["gap"], nb, seed)
        rows.append({"system": name, "questions": len(d), "classifier win": float(d["clf"].mean()), "LLM-judge win": float(d["llm"].mean()),
                     "gap (classifier - LLM judge)": f"{c['estimate']:+.3f} [{c['ci_low']:+.3f}, {c['ci_high']:+.3f}]",
                     "per-question correlation": float(d["clf"].corr(d["llm"]))})
    diffs = []
    for a, b in PAIRS:
        r = paired_diff(g[g["system"] == a], g[g["system"] == b], "gap", nb, seed)
        diffs.append({"comparison": f"gap {a} - gap {b}", "n questions": r["n"],
                      "difference": f"{r['estimate']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]", "excludes 0": bool(r["ci_low"] > 0 or r["ci_high"] < 0)})
    t, dt = pd.DataFrame(rows), pd.DataFrame(diffs)
    log.info(f"\n{t.to_string()}\n{dt.to_string()}")
    path = write_report(args.name, [("Steer win by judge, same comparisons (test, run a, 300 questions, chance 0.5)", t),
                                    ("Is the classifier's excess larger for DPO? (paired over questions; post hoc)", dt)],
                        cfg["paths"]["reports"], {"split": "test", "n_bootstrap": nb, "status": "post hoc (D-060)"})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
