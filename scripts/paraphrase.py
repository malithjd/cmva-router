"""P5 / G3 step 1 — Gen-Z paraphrases of questions with the generator (D-040). Runs on the GPU VM (vLLM).

  python scripts/paraphrase.py                    # all test questions + n_train train questions
  python scripts/paraphrase.py --backend mock     # no GPU: checks the plumbing

-> artifacts/p5/genz_paraphrases.csv (Q, split, Q_genz, ok, reason) and reports/p5_paraphrase.md (counts only).
"""

import argparse
import re

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.load import ROUTER_COLUMNS, load_rows
from cmva.eval.generation import is_refusal
from cmva.eval.report import write_report
from cmva.generation.backends import MockBackend, VLLMOffline
from cmva.utils import get_logger

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def messages(prompt: dict, question: str) -> list[dict]:
    """System rules, then the worked examples as earlier turns, then the question to rewrite."""
    out = [{"role": "system", "content": prompt["system"]}]
    for q, a in prompt.get("examples") or []:
        out += [{"role": "user", "content": q}, {"role": "assistant", "content": a}]
    return out + [{"role": "user", "content": question}]


def pool(df: pd.DataFrame, n_train: int, seed: int) -> pd.DataFrame:
    """Every test question + a seeded sample of train questions. Dev is never paraphrased (D-040)."""
    q = df[["Q", "split"]].drop_duplicates("Q")
    train = q[q["split"] == "train"].sample(n=min(n_train, int((q["split"] == "train").sum())), random_state=seed)
    return pd.concat([q[q["split"] == "test"], train], ignore_index=True)


def clean_output(text: str) -> str:
    t = str(text).strip().splitlines()[0].strip() if str(text).strip() else ""
    return t.strip('"“”').strip()


def check(original: str, para: str, min_ratio: float, max_ratio: float) -> str:
    """'' if usable, else the reason it is dropped."""
    if not para:
        return "empty"
    if is_refusal(para):
        return "refusal"
    if para.casefold() == str(original).strip().casefold():
        return "unchanged"
    ratio = len(para.split()) / max(len(str(original).split()), 1)
    if not min_ratio <= ratio <= max_ratio:
        return f"length ratio {ratio:.2f}"
    return ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["vllm", "mock"], default="vllm")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("generator", "p5", overrides=args.set), get_logger()
    pc, gc = cfg["p5"], cfg["generator"]
    df = load_rows(cfg["paths"]["data_csv"], cfg["values"], cfg["splits"], ROUTER_COLUMNS)
    qs = pool(df, pc["n_train"], cfg["seed"])
    if args.limit:
        qs = qs.groupby("split").head(args.limit).reset_index(drop=True)
    backend = MockBackend() if args.backend == "mock" else VLLMOffline(
        gc["model"], pc["max_tokens"], 0.0, gc.get("chat_template_kwargs"), cfg["seed"], **(gc.get("vllm") or {}))
    prompt = pc["prompts"][pc["prompt_version"]]
    outs = backend.generate([messages(prompt, q) for q in qs["Q"]])
    qs["Q_genz"] = [clean_output(o.text) for o in outs]
    qs["reason"] = [check(q, p, pc["min_ratio"], pc["max_ratio"]) for q, p in zip(qs["Q"], qs["Q_genz"])]
    qs["ok"] = qs["reason"] == ""
    out = resolve(cfg["paths"]["artifacts"]) / pc["out_dir"]
    out.mkdir(parents=True, exist_ok=True)
    qs.to_csv(out / "genz_paraphrases.csv", index=False)
    ok = qs[qs["ok"]]
    summary = pd.DataFrame([{"split": s, "questions": int((qs["split"] == s).sum()), "kept": int((ok["split"] == s).sum())}
                            for s in ("test", "train")])
    stats = {"generator": backend.name, "dropped_by_reason": qs.loc[~qs["ok"], "reason"].str.split().str[0].value_counts().to_dict(),
             "words_original_median": float(qs["Q"].str.split().str.len().median()),
             "words_genz_median": float(ok["Q_genz"].str.split().str.len().median()) if len(ok) else np.nan,
             "share_with_emoji": float(ok["Q_genz"].str.contains(EMOJI).mean()) if len(ok) else np.nan,
             "share_lowercase_start": float(ok["Q_genz"].str[:1].str.islower().mean()) if len(ok) else np.nan}
    path = write_report("p5_paraphrase", [("Counts", summary), ("Filters and style", stats)], cfg["paths"]["reports"],
                        {"rule": "D-040, D-042", "prompt_version": pc["prompt_version"], "min_ratio": pc["min_ratio"],
                         "max_tokens": pc["max_tokens"]})
    log.info(f"{int(qs['ok'].sum())}/{len(qs)} kept | {stats['dropped_by_reason']} | report: {path}")


if __name__ == "__main__":
    main()
