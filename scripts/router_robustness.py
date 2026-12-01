"""P5 / G3 steps 2-3 — router on clean vs Gen-Z test questions, and recovery by augmentation (D-040).

  python scripts/router_robustness.py                 # P1 router; adds the augmented router if artifacts/router_genz exists
  python scripts/router_robustness.py --handcheck-sample      # 50 test paraphrases to label (gate)

-> reports/p5_router_robustness.md, and artifacts/p5/router_scores_genz_<router>.csv (eval-set questions:
   Q, Q_text = Gen-Z text, p_* = that router's scores on the Gen-Z text) for scripts/generate.py --questions.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.labels import build_question_table
from cmva.data.load import ROUTER_COLUMNS, load_rows
from cmva.eval.classification import macro_f1
from cmva.eval.report import write_report
from cmva.eval.stats import mean_diff_ci, paired_bootstrap
from cmva.router.policies import per_item_set_f1, select
from cmva.router.router import Router
from cmva.utils import get_logger


def usable(paras: pd.DataFrame, handcheck: Path) -> pd.DataFrame:
    """Paraphrases that passed the filters and were not rejected in the hand check."""
    ok = paras[paras["ok"].astype(bool)]
    if handcheck.exists():
        hc = pd.read_csv(handcheck)
        bad = set(hc.loc[pd.to_numeric(hc["human_meaning"], errors="coerce") == 0, "Q"])
        ok = ok[~ok["Q"].isin(bad)]
    return ok


def scores(router: Router, texts: list[str]) -> np.ndarray:
    return router.predict_proba(texts)


def item_metrics(P: np.ndarray, router: Router, gold: list[set]) -> dict[str, np.ndarray]:
    pol = router.policies[router.config["k_policy"]]
    return {"set_F1": per_item_set_f1(P, gold, **pol),
            "top1_hit": np.array([int(np.argmax(p)) in g for p, g in zip(P, gold)], dtype=float),
            "k": np.array([len(s) for s in select(P, **pol)], dtype=float)}


def compare(a: dict, b: dict, Pa, Pb, th, Yh, label: str, n_boot: int, seed: int) -> list[dict]:
    rows = [{"comparison": label, "metric": m, **mean_diff_ci(a[m], b[m], n_boot=n_boot, seed=seed)} for m in ("set_F1", "top1_hit")]
    rows.append({"comparison": label, "metric": "macro_F1",
                 **paired_bootstrap(lambda i: macro_f1(Pa[i], th, Yh[i]) - macro_f1(Pb[i], th, Yh[i]), len(Yh), n_boot=n_boot, seed=seed)})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--handcheck-sample", action="store_true")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("router", "p5", "eval", overrides=args.set), get_logger()
    values, pc, ec = cfg["values"], cfg["p5"], cfg["eval"]
    art = resolve(cfg["paths"]["artifacts"])
    p5 = art / pc["out_dir"]
    paras = pd.read_csv(p5 / "genz_paraphrases.csv")
    hc_path = p5 / pc["hand_check_file"]
    if args.handcheck_sample:
        assert not hc_path.exists(), f"{hc_path} exists; labels would be overwritten"
        s = paras[(paras["split"] == "test") & paras["ok"]].sample(pc["hand_check_n"], random_state=pc["hand_check_seed"])
        s[["Q", "Q_genz"]].assign(human_meaning="", human_genz="", note="").to_csv(hc_path, index=False)
        log.info(f"hand-check sheet: {hc_path}")
        return
    assert hc_path.exists(), "label the hand-check sheet first (--handcheck-sample)"
    hc = pd.read_csv(hc_path)
    meaning_ok = int((pd.to_numeric(hc["human_meaning"]) == 1).sum())
    gate = {"meaning_preserved": f"{meaning_ok}/{len(hc)}", "genz_style": f"{int((pd.to_numeric(hc['human_genz']) == 1).sum())}/{len(hc)}",
            "gate": "pass" if meaning_ok >= pc["hand_check_min_ok"] else "FAIL — stop before any analysis"}
    assert meaning_ok >= pc["hand_check_min_ok"], f"hand-check gate failed: {gate}"

    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], ROUTER_COLUMNS)
    qt = build_question_table(df, values, cfg["splits"])
    test = qt.qdf.iloc[qt.idx["test"]].assign(row=qt.idx["test"])
    ok = usable(paras[paras["split"] == "test"], hc_path)
    test = test.merge(ok[["Q", "Q_genz"]], on="Q", how="inner")
    gold = [qt.gold[k] for k in test["row"]]
    Yh = qt.Y_hard[test["row"].values]
    log.info(f"{len(test)} of {len(qt.idx['test'])} test questions have a usable paraphrase")

    routers = {"router": art / "router"} | ({"router_genz": art / "router_genz"} if (art / "router_genz" / "model").exists() else {})
    P, M, rows, levels = {}, {}, [], []
    ev = pd.read_csv(cfg["paths"]["eval_set"])
    for name, path in routers.items():
        r = Router.from_dir(path)
        th = np.asarray(r.config["thresholds"])
        for form, col in (("clean", "Q"), ("genz", "Q_genz")):
            P[name, form] = scores(r, test[col].tolist())
            M[name, form] = item_metrics(P[name, form], r, gold)
            levels.append({"router": name, "questions": form, "set_F1": M[name, form]["set_F1"].mean(),
                           "top1_hit": M[name, form]["top1_hit"].mean(), "macro_F1": macro_f1(P[name, form], th, Yh),
                           "avg_k": M[name, form]["k"].mean(), "k_policy": r.config["k_policy"]})
        rows += compare(M[name, "genz"], M[name, "clean"], P[name, "genz"], P[name, "clean"], th, Yh,
                        f"{name}: Gen-Z − clean", ec["n_bootstrap"], cfg["seed"])
        sub = test[test["Q"].isin(set(ev["Q"]))]
        out = sub[["Q"]].assign(Q_text=sub["Q_genz"].values)
        out[[f"p_{v}" for v in values]] = P[name, "genz"][test["Q"].isin(set(ev["Q"])).values]
        out.to_csv(p5 / f"router_scores_genz_{name}.csv", index=False)
    if "router_genz" in routers:
        th = np.asarray(Router.from_dir(routers["router_genz"]).config["thresholds"])
        for form, label in (("genz", "recovery: augmented − original on Gen-Z"), ("clean", "regression check: augmented − original on clean")):
            rows += compare(M["router_genz", form], M["router", form], P["router_genz", form], P["router", form], th, Yh,
                            label, ec["n_bootstrap"], cfg["seed"])
    table = pd.DataFrame(levels)
    path = write_report("p5_router_robustness", [("Hand-check gate", gate), ("Router metrics (test)", table),
                                                 ("Paired comparisons (95% CI, by question)", pd.DataFrame(rows))],
                        cfg["paths"]["reports"], {"rule": "D-040", "test_questions": len(test)})
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
