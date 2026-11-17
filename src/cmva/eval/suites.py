"""The three evaluation suites (docs/EVAL.md): R = router, W = reward model, G = generation.
Each returns report sections; scripts/ write them with eval.report.write_report."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import numpy as np
import pandas as pd

from cmva.data.labels import PairTable, QuestionTable
from cmva.eval import generation as G
from cmva.eval.classification import auc_per_value, evaluate_split, macro_f1, top1_hit, tune_thresholds
from cmva.eval.plots import reliability_plot
from cmva.eval.reward_checks import length_bias, revision_check
from cmva.eval.stats import mean_diff_ci, paired_bootstrap
from cmva.router.policies import make_policies, per_item_set_f1, policy_table

ROUTER_COMPARISONS = [("deberta+temp", "tfidf_lr"), ("deberta+temp", "prior"), ("tfidf_lr", "prior")]


# ----------------------------------------------------------------------------------------------- R: router
def router_suite(qt: QuestionTable, preds: dict[str, np.ndarray], values: list[str], router_config: dict | None,
                 plot_path: str | Path | None, n_boot: int = 2000, seed: int = 0) -> tuple[list, dict]:
    dev, test = qt.idx["dev"], qt.idx["test"]
    gold_test = [qt.gold[k] for k in test]
    rows, th = [], {}
    for name, P in preds.items():
        th[name] = tune_thresholds(P[dev], qt.Y_hard[dev])
        for s in ("dev", "test"):
            i = qt.idx[s]
            rows.append(evaluate_split(name, P[i], qt.Y_soft[i], qt.Y_hard[i], [qt.gold[k] for k in i], th[name], values, s))
    results = pd.DataFrame(rows)
    sections: list = [("Classification (thresholds tuned on dev)", results)]

    comps = []
    for a, b in ROUTER_COMPARISONS:
        if a in preds and b in preds:
            Pa, Pb, Yh = preds[a][test], preds[b][test], qt.Y_hard[test]
            r = paired_bootstrap(lambda i: macro_f1(Pa[i], th[a], Yh[i]) - macro_f1(Pb[i], th[b], Yh[i]),
                                 len(test), n_boot=n_boot, seed=seed)
            comps.append({"comparison": f"{a} − {b}", "metric": "macro_F1", **r})
            r = paired_bootstrap(lambda i: top1_hit(Pa[i], [gold_test[k] for k in i]) - top1_hit(Pb[i], [gold_test[k] for k in i]),
                                 len(test), n_boot=n_boot, seed=seed)
            comps.append({"comparison": f"{a} − {b}", "metric": "top1_hit", **r})
    if comps:
        sections.append(("Paired bootstrap on test (95% CI)", pd.DataFrame(comps)))

    summary = {"thresholds": {k: dict(zip(values, v.round(2).tolist())) for k, v in th.items()}}
    if router_config and "deberta+temp" in preds:
        pol = make_policies(router_config["thresholds"], router_config["entropy_cutoffs"], router_config.get("k_max", 3))
        table = policy_table(preds["deberta+temp"], qt.gold, qt.idx, pol)
        sections.append((f"k-policies on calibrated scores (chosen on dev: {router_config['k_policy']})", table))
        P_cal = preds["deberta+temp"][test]
        f = {n: per_item_set_f1(P_cal, gold_test, **kw) for n, kw in pol.items()}
        chosen = router_config["k_policy"]
        kc = [{"comparison": f"{chosen} − {other}", "metric": "set_F1", **mean_diff_ci(f[chosen], f[other], n_boot=n_boot, seed=seed)}
              for other in pol if other != chosen]
        sections.append(("k-policy paired bootstrap on test (95% CI)", pd.DataFrame(kc)))
        summary["k_policy"] = chosen
    if plot_path and "deberta" in preds and "deberta+temp" in preds:
        reliability_plot({"before": preds["deberta"][test], "after temperature scaling": preds["deberta+temp"][test]},
                         qt.Y_soft[test], plot_path)
        sections.append(("Calibration plot", f"![calibration]({Path(plot_path).name})"))
    return sections, summary


# ----------------------------------------------------------------------------------------------- W: reward
def reward_suite(pt: PairTable, P_test: np.ndarray, rows_test: pd.DataFrame, score: Callable, values: list[str],
                 gates: dict) -> tuple[list, dict]:
    test = pt.idx["test"]
    auc = auc_per_value(P_test, pt.Y_soft[test], pt.mask[test], values)
    wins, overall = revision_check(score, rows_test, values)
    bias = length_bias(P_test, pt.Y_soft[test], pt.mask[test], pt.qa["A"].values[test].tolist(), values)
    mean_auc = float(auc["AUC"].mean())
    max_rho = float(bias["spearman_rho"].abs().max()) if not bias.empty else float("nan")
    verdict = {
        "mean_AUC": round(mean_auc, 3),
        "AUC_gate": "pass" if mean_auc >= gates["auc_good"] else ("weak" if mean_auc >= gates["auc_floor"] else "fail"),
        "revision_win_rate": round(overall, 3),
        "revision_gate": "pass" if overall >= gates["revision_min"] else "fail",
        "max_abs_length_rho": round(max_rho, 3),
        "length_gate": "pass" if max_rho < gates["length_rho_ok"] else ("watch" if max_rho < gates["length_rho_bad"] else "fail"),
    }
    sections = [("Gate summary", verdict), ("Test AUC per value", auc),
                ("Revision check (human revision vs the chatbot answer it fixed)", wins),
                ("Length bias (Spearman ρ within label class)", bias)]
    return sections, verdict


# ----------------------------------------------------------------------------------------------- G: generation
def generation_suite(gen: pd.DataFrame, ev: pd.DataFrame, values: list[str], reward_fn: Callable | None,
                     baseline: str | None, rouge_types, n_boot: int = 2000, seed: int = 0) -> tuple[list, pd.DataFrame]:
    items = G.score_items(gen, ev, values, reward_fn, rouge_types)
    summary = G.summarize(items, len(ev), rouge_types)
    sections = [("Per-config summary", summary)]
    bd = G.breakdown(items)
    if not bd.empty:
        sections.append(("rᵀc by question type (single vs multi-value)", bd))
    if baseline:
        cmp = G.compare_to_baseline(items, baseline, n_boot=n_boot, seed=seed)
        if not cmp.empty:
            sections.append((f"Paired bootstrap vs {baseline} (95% CI)", cmp))
    missing = {c: len(ev) - len(g) for c, g in items.groupby("config") if len(g) < len(ev)}
    if missing:
        sections.append(("Coverage warnings (eval_ids missing per config)", missing))
    return sections, items
