"""P7: our ROUGE vs the paper's Figure 2 (CMVA-GS), with the success bar and guards of D-044.

  python scripts/paper_compare.py --items artifacts/eval/dev_sft1_items.csv --split dev --name dev_sft1_vs_paper \\
      --headline B4_router_g17 [--prompt-items artifacts/eval/g12_v2_dev_items.csv]

--items: per-item CSV from scripts/evaluate.py generation (single-reference ROUGE with stemming, value match, refusals).
--prompt-items: the prompt-based system on the same split, for the value-match guard (paired by eval_id and config).
Baselines computed here: the question echoed back, the nearest train question's revision, another human revision.
"""

import argparse
import json

import numpy as np
import pandas as pd
from rouge_score import rouge_scorer
from sklearn.feature_extraction.text import TfidfVectorizer

import _bootstrap  # noqa: F401
from cmva.config import load_config
from cmva.data.eval_set import load_eval_set
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.report import write_report
from cmva.eval.stats import mean_diff_ci
from cmva.utils import get_logger

ROUGE = ["rouge1", "rouge2", "rougeL", "rougeLsum"]
PAPER = {"rouge1": 0.217, "rouge2": 0.057, "rougeL": 0.165, "rougeLsum": 0.166}   # CMVA-GS, read off Fig. 2 (D-044)


def rouge_items(preds, refs, stem: bool = True) -> pd.DataFrame:
    sc = rouge_scorer.RougeScorer(ROUGE, use_stemmer=stem)
    return pd.DataFrame([{t: s[t].fmeasure for t in ROUGE} for s in (sc.score(r, p) for p, r in zip(preds, refs))])


def mean_ci(x: np.ndarray, n_boot: int, seed: int) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    boots = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n_boot)]
    return float(x.mean()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def baselines(ev: pd.DataFrame, train: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Per-item ROUGE of three reference points that need no model."""
    out = {"echo the question": rouge_items(ev["Q"], ev["reference"]).assign(eval_id=ev["eval_id"].values)}
    tr = train.drop_duplicates("Q")
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True).fit(tr["Q"])
    nn = (vec.transform(ev["Q"]) @ vec.transform(tr["Q"]).T).toarray().argmax(1)
    out["nearest train revision"] = rouge_items(tr["worker_answer"].values[nn], ev["reference"]).assign(eval_id=ev["eval_id"].values)
    refs = ev["references"].apply(lambda r: r if isinstance(r, list) else json.loads(r))
    other = [(e, next(x for x in rr if x != ref), ref) for e, rr, ref in zip(ev["eval_id"], refs, ev["reference"]) if len(set(rr)) > 1]
    out["another human revision"] = rouge_items([o for _, o, _ in other], [r for _, _, r in other]).assign(eval_id=[e for e, _, _ in other])
    return out


def human_value_match(ev: pd.DataFrame, values: list[str], express) -> pd.Series:
    """Value match (profile) of the human reference answer itself: the yardstick of the D-048 fallback guard."""
    from cmva.reward.scorer import value_match
    E = express(ev["Q"].tolist(), ev["reference"].astype(str).tolist())
    return pd.Series(value_match(E, ev[[f"c_{v}" for v in values]].values), index=ev["eval_id"].values)


def verdict(table: pd.DataFrame, headline: str, items: pd.DataFrame, echo: pd.DataFrame, prompt: pd.DataFrame | None,
            n_boot: int, seed: int, human: pd.Series | None = None, human_margin: float = 0.05) -> dict:
    row = table.set_index("system").loc[headline]
    v = {f"{t}: CI lower {row[f'{t}_low']:.3f} > paper {PAPER[t]}": bool(row[f"{t}_low"] > PAPER[t]) for t in ROUGE}
    v["ROUGE-L >= 0.20"] = bool(row["rougeL"] >= 0.20)
    h = items[items["config"] == headline].set_index("eval_id")
    e = echo.set_index("eval_id").loc[h.index]
    r = mean_diff_ci(h["rougeL"].values, e["rougeL"].values, n_boot=n_boot, seed=seed)
    v[f"beats echo baseline on ROUGE-L: {r['estimate']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]"] = bool(r["ci_low"] > 0)
    v[f"refusals {h['refusal'].mean():.3f} <= 0.01"] = bool(h["refusal"].mean() <= 0.01)
    if prompt is not None and headline in set(prompt["config"]):
        p = prompt[prompt["config"] == headline].set_index("eval_id")["vmatch_profile"]
        common = h.index.intersection(p.index)
        r = mean_diff_ci(h.loc[common, "vmatch_profile"].values, p.loc[common].values, n_boot=n_boot, seed=seed)
        v[f"value match vs prompt-based: {r['estimate']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}] (not lower)"] = bool(r["ci_high"] >= 0)
    v["ALL PASS"] = all(v.values())
    if human is not None:          # D-048 fallback: replaces the prompt-based value guard
        common = h.index.intersection(human.index)
        d = float((h.loc[common, "vmatch_profile"] - human.loc[common]).mean())
        rest = {k: x for k, x in v.items() if not k.startswith("value match vs prompt") and k != "ALL PASS"}
        v[f"FALLBACK value match vs human reference: {d:+.3f} (>= -{human_margin})"] = d >= -human_margin
        v["ALL PASS with fallback guard"] = all(rest.values()) and d >= -human_margin
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", required=True)
    ap.add_argument("--split", choices=["dev", "test"], required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--headline", default="B4_router_g17")
    ap.add_argument("--prompt-items", default=None)
    ap.add_argument("--human-guard", action="store_true", help="also apply the D-048 fallback guard (human reference)")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("eval", overrides=args.set), get_logger()
    values, es, nb, seed = cfg["values"], cfg["eval"]["eval_set"], cfg["eval"]["n_bootstrap"], cfg["seed"]
    path, sha = (cfg["paths"]["eval_set_dev"], es.get("dev_sha256")) if args.split == "dev" else (cfg["paths"]["eval_set"], es.get("sha256"))
    ev = load_eval_set(path, values, sha)
    items = pd.read_csv(args.items)
    rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    base = baselines(ev, rows[rows["split"] == "train"])
    table = [{"system": "CMVA-GS (paper, Fig. 2)", "n": None, **PAPER}]
    for name, x in [*items.groupby("config", sort=False), *base.items()]:
        row = {"system": name, "n": len(x)}
        for t in ROUGE:
            m, lo, hi = mean_ci(x[t].values, nb, seed)
            row.update({t: m, f"{t}_low": lo, f"{t}_high": hi})
        if name in set(items["config"]):
            un = rouge_items(x["response"], x["reference"], stem=False)["rougeL"].mean() if "response" in x else np.nan
            row.update({"rougeL_unstemmed": un, "words": x["words"].mean(), "value_match": x["vmatch_profile"].mean(),
                        "refusal": x["refusal"].mean()})
        table.append(row)
    table = pd.DataFrame(table)
    prompt = pd.read_csv(args.prompt_items) if args.prompt_items else None
    human = None
    if args.human_guard:
        from cmva.config import resolve
        from cmva.reward.scorer import ValueExpressionModel
        vcfg = load_config("value_expr")["value_expr"]
        express = ValueExpressionModel.from_dir(resolve(cfg["paths"]["artifacts"]) / f"{vcfg['out_prefix']}_{vcfg['input']}").score
        human = human_value_match(ev, values, express)
        table.loc[table["system"] == "another human revision", "value_match"] = float(human.mean())
    v = verdict(table, args.headline, items, base["echo the question"], prompt, nb, seed, human)
    show = table[["system", "n", *ROUGE, "rougeL_low", "rougeL_high", "rougeL_unstemmed", "words", "value_match", "refusal",
                  *[f"{t}_{e}" for t in ROUGE if t != "rougeL" for e in ("low", "high")]]]
    out = write_report(args.name, [(f"ROUGE, single reference ({args.split}; 95% CI by resampling questions)", show),
                                   (f"D-044 success bar and guards (headline: {args.headline})", v)],
                       cfg["paths"]["reports"], {"items": args.items, "split": args.split, "paper": "CMVA-GS, read off Fig. 2"})
    log.info(f"ALL PASS: {v['ALL PASS']} | report: {out}")


if __name__ == "__main__":
    main()
