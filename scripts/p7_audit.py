"""Write-up audit (D-052): recompute, with paired CIs, the figures the P6 write-up could not trace to a report.

  python scripts/p7_audit.py        # -> reports/p7_audit.md (needs the local artifacts/eval items and the reward model)

1. rᵀc of the human reference on the TEST set (D-051 quoted 0.757, the dev value of D-047).
2. A3 − A2 value match over ALL test questions (D-051 and RESULTS quoted the single-value row as overall).
3. B5 − B4 value match over all test questions (RESULTS quoted a difference of point estimates).
4. B0 (no tags) − A3 single-reference ROUGE (D-051 point 3: "the tags barely move ROUGE", untested until now).
"""

import argparse

import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.eval.report import write_report
from cmva.eval.stats import mean_diff_ci
from cmva.reward.scorer import RewardModel, profile_score
from cmva.utils import get_logger

ITEMS = "artifacts/eval/{}_items.csv"


def paired(items: pd.DataFrame, a: str, b: str, metric: str, seed: int, n_boot: int) -> dict:
    """mean(a − b) over the questions both configs answered, with a paired bootstrap CI."""
    p = items.pivot(index="eval_id", columns="config", values=metric)[[a, b]].dropna()
    r = mean_diff_ci(p[a].values, p[b].values, seed=seed, n_boot=n_boot)
    return {"n": len(p), "mean_a": round(float(p[a].mean()), 4), "mean_b": round(float(p[b].mean()), 4),
            "a_minus_b": round(r["estimate"], 4), "ci_low": round(r["ci_low"], 4), "ci_high": round(r["ci_high"], 4),
            "excludes_0": r["excludes_0"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("reward", "eval", overrides=args.set), get_logger()
    values, seed, n_boot = cfg["values"], cfg["seed"], cfg["eval"]["n_bootstrap"]
    ev = load_eval_set(cfg["paths"]["eval_set"], values, cfg["eval"]["eval_set"]["sha256"])   # frozen test set

    # 1. human reference rᵀc on test, next to A3 (same questions, paired)
    scorer = RewardModel.from_dir(resolve(cfg["paths"]["artifacts"]) / cfg["reward"]["out_subdir"])
    C = ev[[f"c_{v}" for v in values]].values
    ref = ev[["eval_id"]].assign(config="human_reference",
                                 rtc_profile=profile_score(scorer.score(ev["Q"].tolist(), ev["reference"].astype(str).tolist()), C))
    rtc = []
    for run in "ab":
        it = pd.read_csv(ITEMS.format(f"test_sft2_{run}"))
        both = pd.concat([it[["eval_id", "config", "rtc_profile"]], ref])
        rtc.append({"run": run, **paired(both, "A3_router_profile_g17", "human_reference", "rtc_profile", seed, n_boot)})

    # 2-3. overall value-match differences
    vm = []
    for name in ("test_sft2_a", "test_sft2_b", "p4_test_a", "p4_test_b"):
        it = pd.read_csv(ITEMS.format(name))
        pairs = [("A3_router_profile_g17", "A2_profile_only")]
        if name.startswith("p4"):
            pairs.append(("B5_router_g17_rag", "B4_router_g17"))
        for a, b in pairs:
            if {a, b} <= set(it["config"]):
                vm.append({"items": name, "comparison": f"{a} − {b}", **paired(it, a, b, "vmatch_profile", seed, n_boot)})

    # 4. no tags vs headline, single-reference ROUGE
    rg = []
    for run in "ab":
        it = pd.read_csv(ITEMS.format(f"test_sft2_{run}"))
        for m in ("rouge1", "rouge2", "rougeL", "rougeLsum"):
            rg.append({"run": run, "metric": m, **paired(it, "B0_no_values", "A3_router_profile_g17", m, seed, n_boot)})

    sections = [("1. rᵀc: A3 vs the human reference, test (profile)", pd.DataFrame(rtc)),
                ("2-3. Value match over all test questions (paired)", pd.DataFrame(vm)),
                ("4. B0 (no tags) − A3, single-reference ROUGE (paired)", pd.DataFrame(rg))]
    path = write_report("p7_audit", sections, cfg["paths"]["reports"], {"reward_device": scorer.rt.describe()})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
