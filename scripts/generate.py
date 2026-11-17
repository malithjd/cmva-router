"""Phase 3/4 — generate answers for the eval set with one or more configurations (A1–B5).

Writes artifacts/runs/<name>.jsonl in the format of docs/EVAL.md §G, plus reports/<name>_gen.md (counts, answer
length, refusals, format adherence, speed). With several prompt versions (--prompt-version v0,v1) the model is
loaded once and each version gets its own file, artifacts/runs/<name>_<version>.jsonl. Score it afterwards with: python scripts/evaluate.py generation --generations ...

  python scripts/generate.py --name pilot_x --split dev --limit 50 --configs B1_single_all_values,B4_router_g17 \\
      --backend vllm --model <hf repo id>
  python scripts/generate.py --name p3_baselines --split test --configs A1_aggregator,A2_profile_only,B1_single_all_values,B2_always_care
  python scripts/generate.py --name dry --split dev --limit 5 --backend mock        # no GPU, checks the plumbing

Latency: the full pass is batched, so its timings are throughput, not latency. Per-item latency is measured in a
second pass over the first `generator.latency_sample` items, one item at a time (D-029).
"""

import argparse
import json
import time

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from cmva.config import load_config, resolve
from cmva.data.eval_set import load_eval_set
from cmva.data.load import REWARD_COLUMNS, load_rows
from cmva.eval.generation import has_thinking, is_refusal
from cmva.eval.report import write_report
from cmva.generation.backends import Backend, MockBackend, OpenAICompatible, VLLMOffline
from cmva.generation.pipelines import run_config
from cmva.generation.prompts import PromptSet
from cmva.generation.retrieval import make_retriever
from cmva.generation.routing import routed_weights
from cmva.utils import get_logger, load_json


def load_items(cfg: dict, split: str, limit: int | None) -> tuple[pd.DataFrame, dict]:
    """Eval items joined with the router's scores for their questions (no router model needed here)."""
    values, es = cfg["values"], cfg["eval"]["eval_set"]
    path, sha = (cfg["paths"]["eval_set_dev"], es.get("dev_sha256")) if split == "dev" else (cfg["paths"]["eval_set"], es.get("sha256"))
    ev = load_eval_set(path, values, sha)
    art = resolve(cfg["paths"]["artifacts"]) / cfg["router"]["out_subdir"]
    preds = pd.read_csv(art / f"router_preds_{split}.csv")[["Q", *[f"p_{v}" for v in values]]]
    items = ev.merge(preds, on="Q", how="left", validate="one_to_one")
    assert items[[f"p_{v}" for v in values]].notna().all().all(), "some eval questions have no router scores"
    return (items.head(limit) if limit else items), load_json(art / "router_config.json")


def make_backend(kind: str, model: str | None, gc: dict, seed: int) -> Backend:
    if kind == "mock":
        return MockBackend()
    if kind == "openai":
        return OpenAICompatible(model, gc["max_tokens"], gc["temperature"], gc["concurrency"], gc["request_timeout_s"])
    assert model, "--model (or generator.model) is required for the vllm backend"
    return VLLMOffline(model, gc["max_tokens"], gc["temperature"], gc.get("chat_template_kwargs"), seed, **(gc.get("vllm") or {}))


def build_examples(cfg: dict, items: pd.DataFrame, thresholds, k_max: int) -> dict[str, list[tuple[str, str]]]:
    """G11 few-shot examples for B5: eval_id -> [(train question, revision)] using B4's routed values."""
    values, rc = cfg["values"], cfg["generator"]["rag"]
    rows = load_rows(cfg["paths"]["data_csv"], values, cfg["splits"], REWARD_COLUMNS)
    retriever = make_retriever(rows[rows["split"] == "train"], values, rc)
    out = {}
    for r in items.itertuples(index=False):
        w = routed_weights("B4_router_g17", values, np.zeros(len(values)),
                           np.array([getattr(r, f"p_{v}") for v in values]), thresholds, k_max)
        out[r.eval_id] = retriever.examples(r.Q, list(w), rc["k"])
    if hasattr(retriever, "release"):
        retriever.release()
    return out


def measure_latency(config: str, items: pd.DataFrame, n: int, **kw) -> dict[str, float]:
    """Wall time per item when items are answered one at a time (A1: its five agents in one batch, then the aggregator)."""
    out = {}
    for k in range(min(n, len(items))):
        one = items.iloc[[k]]
        t0 = time.perf_counter()
        run_config(config, one, **kw)
        out[one["eval_id"].iloc[0]] = time.perf_counter() - t0
    return out


def format_stats(config: str, rows: list[dict], seconds: float, max_words: int) -> dict:
    words = pd.Series([len(r["response"].split()) for r in rows])
    return {"config": config, "items": len(rows), "calls_per_item": rows[0]["n_calls"],
            "empty": float((words == 0).mean()), "refusal": float(pd.Series([is_refusal(r["response"]) for r in rows]).mean()),
            "words_mean": float(words.mean()), "words_p95": float(words.quantile(0.95)),
            f"over_{max_words}_words": float((words > max_words).mean()),
            "thinking_markers": float(pd.Series([has_thinking(r["response"]) for r in rows]).mean()),
            "batch_seconds": seconds, "items_per_second": len(rows) / seconds if seconds > 0 else float("nan"),
            "completion_tokens_mean": float(pd.Series([r["completion_tokens"] for r in rows]).mean())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="run name -> artifacts/runs/<name>.jsonl and reports/<name>_gen.md")
    ap.add_argument("--configs", default=None, help="comma-separated config ids (default: all single-call baselines)")
    ap.add_argument("--split", choices=["test", "dev"], default="dev")
    ap.add_argument("--limit", type=int, default=None, help="first N eval items only (pilots)")
    ap.add_argument("--backend", choices=["vllm", "openai", "mock"], default=None)
    ap.add_argument("--model", default=None, help="generator model id (default: generator.model)")
    ap.add_argument("--prompt-version", default=None, help="one version, or several comma-separated (one file each)")
    ap.add_argument("--questions", default=None,
                    help="CSV (Q, Q_text, p_*): send Q_text instead of Q and use these router scores (P5); other items dropped")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    cfg, log = load_config("router", "eval", "generator", "prompts", overrides=args.set), get_logger()
    gc, values = cfg["generator"], cfg["values"]
    configs = args.configs.split(",") if args.configs else ["A2_profile_only", "B1_single_all_values", "B2_always_care"]
    unknown = [c for c in configs if c not in gc["configs"]]
    assert not unknown, f"unknown config ids: {unknown}"

    items, router_cfg = load_items(cfg, args.split, args.limit)
    if args.questions:
        p_cols = [f"p_{v}" for v in values]
        ov = pd.read_csv(resolve(args.questions))[["Q", "Q_text", *p_cols]]
        items = items.drop(columns=p_cols).merge(ov, on="Q", how="inner", validate="one_to_one")
        items["Q"] = items.pop("Q_text")
        log.info(f"--questions: {len(items)} items with replaced text and router scores")
    versions = args.prompt_version.split(",") if args.prompt_version else [None]
    prompt_sets = [PromptSet.from_config(cfg, v) for v in versions]
    model = args.model or gc.get("model")
    examples = build_examples(cfg, items, router_cfg["thresholds"], router_cfg.get("k_max", 3)) \
        if "B5_router_g17_rag" in configs else None            # before the generator takes the GPU
    backend = make_backend(args.backend or gc["backend"], model, gc, cfg["seed"])
    log.info(f"{len(items)} {args.split} items | configs {configs} | generator {backend.name} | "
             f"prompts {[p.version for p in prompt_sets]}")

    stats, outputs = [], []
    for ps in prompt_sets:
        kw = {"backend": backend, "ps": ps, "values": values, "thresholds": router_cfg["thresholds"],
              "k_max": router_cfg.get("k_max", 3), "examples": examples}
        stem = args.name if len(prompt_sets) == 1 else f"{args.name}_{ps.version}"
        out = resolve(cfg["paths"]["artifacts"]) / gc["out_dir"] / f"{stem}.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        outputs.append(str(out))
        with open(out, "w") as f:
            for config in configs:
                t0 = time.perf_counter()
                rows = run_config(config, items, **kw)
                seconds = time.perf_counter() - t0
                latency = measure_latency(config, items, gc["latency_sample"], **kw)
                for r in rows:
                    r["latency_s"] = latency.get(r["eval_id"])
                    r["generator"] = backend.name
                    f.write(json.dumps(r) + "\n")
                stats.append({"prompt_version": ps.version, **format_stats(config, rows, seconds, gc["max_words"])})
                log.info(f"{ps.version} {config}: {len(rows)} items in {seconds:.1f}s | words mean "
                         f"{stats[-1]['words_mean']:.1f} | refusals {stats[-1]['refusal']:.2f} | latency sample {len(latency)}")
    meta = {"generator": backend.name, "split": args.split, "items": len(items),
            "prompt_versions": ",".join(p.version for p in prompt_sets),
            "max_tokens": gc["max_tokens"], "temperature": gc["temperature"], "latency_sample": gc["latency_sample"]}
    if (args.backend or gc["backend"]) == "vllm":
        from cmva.utils import get_runtime
        meta["runtime"] = get_runtime().describe()
    path = write_report(f"{args.name}_gen", [("Generation summary", pd.DataFrame(stats))], cfg["paths"]["reports"], meta)
    log.info(f"generations: {', '.join(outputs)} | report: {path}")


if __name__ == "__main__":
    main()
