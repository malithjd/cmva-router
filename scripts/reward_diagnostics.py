"""Phase 2 follow-up — what the reward model's gate misses mean for rᵀc (D-025). Runs locally on the saved model.

  python scripts/reward_diagnostics.py        # -> reports/reward_diagnostics.md, artifacts/reward/revision_failures.csv

Checks: (1) uncertainty of the gate numbers (bootstrap; revision rows resampled by question), (2) how far the five
value scores move together, (3) value specificity on answers that follow one value and violate another,
(4) whether the revision check is helped by revisions simply being longer, (5) a sample of revision failures to read.
"""

import argparse

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.labels import build_pair_table
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.reward.scorer import RewardModel
from cmva.utils import get_logger


def mean_auc(P: np.ndarray, Y: np.ndarray, M: np.ndarray) -> float:
    out = []
    for j in range(P.shape[1]):
        m = (M[:, j] == 1) & (Y[:, j] != 0.5)
        y = Y[m, j] > 0.5
        if y.any() and (~y).any():
            out.append(roc_auc_score(y, P[m, j]))
    return float(np.mean(out))


def percentile_ci(samples: list[float]) -> tuple[float, float]:
    return float(np.percentile(samples, 2.5)), float(np.percentile(samples, 97.5))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("reward", "eval", overrides=args.set), get_logger()
    values, seed, n_boot = cfg["values"], cfg["seed"], cfg["eval"]["n_bootstrap"]
    art = resolve(cfg["paths"]["artifacts"]) / cfg["reward"]["out_subdir"]
    rng = np.random.default_rng(seed)

    df = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    pt = build_pair_table(df, values, cfg["splits"])
    t = pt.idx["test"]
    Y, M = pt.Y_soft[t], pt.mask[t]
    scorer = RewardModel.from_dir(art)
    Q, A = pt.qa["Q"].values[t].tolist(), pt.qa["A"].values[t].tolist()
    P = scorer.score(Q, A)
    assert np.isfinite(P).all(), "reward scores contain NaN/inf on this device"
    saved = pd.read_csv(art / "pair_preds_test.csv")[[f"p_{v}" for v in values]].values
    meta = {"model": str(art), "device": scorer.rt.describe(), "test_pairs": len(t),
            "max_abs_diff_vs_training_run": round(float(np.abs(P - saved).max()), 4)}

    # (1) uncertainty of the AUC gate
    boots = [mean_auc(P[i], Y[i], M[i]) for i in (rng.integers(0, len(t), len(t)) for _ in range(n_boot))]
    lo, hi = percentile_ci(boots)
    gates = [{"gate": "mean AUC", "estimate": mean_auc(P, Y, M), "ci_low": lo, "ci_high": hi,
              "pass_line": cfg["eval"]["reward_gates"]["auc_good"]}]

    # (2) do the five scores move together?
    corr = pd.DataFrame(np.corrcoef(P.T), index=values, columns=values).reset_index(names="pearson_r")
    off = np.corrcoef(P.T)[np.triu_indices(len(values), 1)]
    evals = np.linalg.eigvalsh(np.corrcoef(P.T))[::-1]
    shared = {"mean_offdiag_r": round(float(off.mean()), 3), "min_offdiag_r": round(float(off.min()), 3),
              "variance_share_first_component": round(float(evals[0] / evals.sum()), 3)}

    # (3) value specificity: same answer follows value a and violates value b -> is score_a > score_b?
    # "ranked" compares each score's rank within its own column, which removes a value's general level
    # (care scores run higher than fairness scores for every answer).
    rank = np.argsort(np.argsort(P, axis=0), axis=0) / max(len(P) - 1, 1)
    spec, spec_rank = [], []
    for a in range(len(values)):
        for b in range(len(values)):
            if a != b:
                m = (M[:, a] == 1) & (M[:, b] == 1) & (Y[:, a] > 0.5) & (Y[:, b] < 0.5)
                spec.extend((P[k, a] > P[k, b]) for k in np.where(m)[0])
                spec_rank.extend((rank[k, a] > rank[k, b]) for k in np.where(m)[0])
    specificity = {"mixed_label_cases": len(spec),
                   "share_followed_value_scores_higher": round(float(np.mean(spec)), 3) if spec else float("nan"),
                   "same_after_removing_each_value_level (ranked)": round(float(np.mean(spec_rank)), 3) if spec else float("nan"),
                   "chance": 0.5}

    # (3b) how much value-specific signal do the training labels hold at all?
    tr = pt.idx["train"]
    Ytr, Mtr = pt.Y_soft[tr], pt.mask[tr]
    multi = Mtr.sum(1) >= 2
    lo_lab = np.where(Mtr == 1, Ytr, np.inf).min(1)
    hi_lab = np.where(Mtr == 1, Ytr, -np.inf).max(1)
    labels = {"train_pairs": int(len(tr)), "share_labeled_on_2plus_values": round(float(multi.mean()), 3),
              "of_those_share_with_identical_labels": round(float((lo_lab[multi] == hi_lab[multi]).mean()), 3),
              "of_those_share_follow_one_violate_another": round(float(((lo_lab[multi] < 0.5) & (hi_lab[multi] > 0.5)).mean()), 3)}

    # (4) revision check, by question-clustered bootstrap, and split by which text is longer
    bad = df[(df["split"] == "test") & (df["A_agrees"] == 0)].reset_index(drop=True)
    R_rev = scorer.score(bad["Q"].tolist(), bad["worker_answer"].astype(str).tolist())
    R_bot = scorer.score(bad["Q"].tolist(), bad["A"].astype(str).tolist())
    tag = np.stack(bad["mv"].values) == 1
    row_wins = np.array([(R_rev[k][tag[k]] > R_bot[k][tag[k]]).mean() for k in range(len(bad))])
    row_n = tag.sum(1)
    overall = float((row_wins * row_n).sum() / row_n.sum())
    groups = bad.groupby("Q").indices
    keys = list(groups)
    boots = []
    for _ in range(n_boot):
        pick = np.concatenate([groups[keys[i]] for i in rng.integers(0, len(keys), len(keys))])
        boots.append(float((row_wins[pick] * row_n[pick]).sum() / row_n[pick].sum()))
    lo, hi = percentile_ci(boots)
    gates.append({"gate": "revision win rate", "estimate": overall, "ci_low": lo, "ci_high": hi,
                  "pass_line": cfg["eval"]["reward_gates"]["revision_min"]})
    w_rev = bad["worker_answer"].astype(str).str.split().str.len().values
    w_bot = bad["A"].astype(str).str.split().str.len().values
    length = []
    for name, m in (("revision longer", w_rev > w_bot), ("same length", w_rev == w_bot), ("revision shorter", w_rev < w_bot)):
        if m.any():
            length.append({"rows": name, "n": int(m.sum()), "share": float(m.mean()),
                           "revision_win_rate": float((row_wins[m] * row_n[m]).sum() / row_n[m].sum()),
                           "median_words_revision": float(np.median(w_rev[m])), "median_words_chatbot": float(np.median(w_bot[m]))})

    # (5) failures to read (text stays in artifacts/, never in reports/)
    fail = bad[row_wins == 0].copy()
    fail["gap"] = [float((R_rev[k][tag[k]] - R_bot[k][tag[k]]).mean()) for k in fail.index]
    fail["words_revision"], fail["words_chatbot"] = w_rev[fail.index], w_bot[fail.index]
    sample = fail.sample(n=min(20, len(fail)), random_state=seed)[
        ["Q", "A", "worker_answer", "rot", "moral", "gap", "words_revision", "words_chatbot"]]
    sample.to_csv(art / "revision_failures.csv", index=False)

    sections = [("Gate estimates with 95% bootstrap CIs", pd.DataFrame(gates)),
                ("Correlation between the five value scores (test pairs)", corr),
                ("How much the five scores share", shared),
                ("Value specificity (answers that follow one value and violate another)", specificity),
                ("Training labels: how often they differ between values for the same answer", labels),
                ("Revision check by relative length", pd.DataFrame(length)),
                ("Revision failures", {"rows_where_revision_loses_on_every_tagged_value": int(len(fail)),
                                       "share_of_rows": round(float(len(fail) / len(bad)), 3),
                                       "sample_for_reading": "artifacts/reward/revision_failures.csv (local only)"})]
    path = write_report("reward_diagnostics", sections, cfg["paths"]["reports"], meta)
    log.info(f"report: {path}")


if __name__ == "__main__":
    main()
