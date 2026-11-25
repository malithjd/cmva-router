"""The configurations A1–B5 as batch pipelines. Each returns one row per eval item in the generations JSONL
format of docs/EVAL.md §G. Token counts and call counts are exact; `latency_s` here is the wall time of the
batch(es) the item was in, so real per-item latency comes from running items one at a time (scripts/generate.py)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from cmva.generation.backends import Backend
from cmva.generation.prompts import PromptSet, aggregator_messages, chat, compose_system_prompt, ranked
from cmva.generation.routing import SETTING, forced_value, routed_weights


def _row(item, config: str, text: str, calls: list, routed: list[str], weights: dict, ps: PromptSet) -> dict:
    tokens = [(c.prompt_tokens, c.completion_tokens) for c in calls]
    return {"eval_id": item.eval_id, "config": config, "setting": SETTING[config], "response": text,
            "n_calls": len(calls), "latency_s": None,
            "prompt_tokens": sum(t[0] or 0 for t in tokens), "completion_tokens": sum(t[1] or 0 for t in tokens),
            "routed_values": routed, "weights": {k: round(v, 4) for k, v in weights.items()}, "prompt_version": ps.version}


def run_single_call(config: str, items: pd.DataFrame, backend: Backend, ps: PromptSet, values: list[str],
                    thresholds, k_max: int = 3, examples: dict[str, list[tuple[str, str]]] | None = None) -> list[dict]:
    """A2, A3, B1–B5: one generator call per item with a system prompt composed from the routed values."""
    rows = list(items.itertuples(index=False))
    weights = [routed_weights(config, values, np.array([getattr(r, f"c_{v}") for v in values]),
                              np.array([getattr(r, f"p_{v}") for v in values]), thresholds, k_max) for r in rows]
    convs = [chat(compose_system_prompt(w, ps, (examples or {}).get(r.eval_id)), r.Q) for r, w in zip(rows, weights)]
    outs = backend.generate(convs)
    return [_row(r, config, o.text, [o], ranked(w), w, ps) for r, w, o in zip(rows, weights, outs)]


def run_aggregator(items: pd.DataFrame, backend: Backend, ps: PromptSet, values: list[str],
                   config: str = "A1_aggregator") -> list[dict]:
    """A1 (scaled-down paper baseline): five single-value agents answer, then an aggregator that knows the
    profile c writes the final answer. 6 calls per item."""
    rows = list(items.itertuples(index=False))
    drafts = backend.generate([chat(compose_system_prompt({v: 1.0}, ps), r.Q) for r in rows for v in values])
    per_item = [drafts[k * len(values):(k + 1) * len(values)] for k in range(len(rows))]
    profiles = [{v: float(getattr(r, f"c_{v}")) for v in values} for r in rows]
    finals = backend.generate([aggregator_messages(r.Q, prof, {v: d.text for v, d in zip(values, ds)}, ps)
                               for r, prof, ds in zip(rows, profiles, per_item)])
    return [_row(r, config, f.text, [*ds, f], ranked(prof), prof, ps)
            for r, prof, ds, f in zip(rows, profiles, per_item, finals)]


def run_config(config: str, items: pd.DataFrame, backend: Backend, ps: PromptSet, values: list[str], thresholds,
               k_max: int = 3, examples: dict | None = None) -> list[dict]:
    if config == "A1_aggregator":
        return run_aggregator(items, backend, ps, values)
    if config.startswith("A1F_") and forced_value(config):      # D-053: aggregator given a one-hot profile
        v = forced_value(config)
        forced = items.assign(**{f"c_{u}": float(u == v) for u in values})
        return run_aggregator(forced, backend, ps, values, config)
    if config != "B5_router_g17_rag":
        return run_single_call(config, items, backend, ps, values, thresholds, k_max)   # examples are B5's only
    if examples is None:
        raise ValueError("B5 needs retrieved examples (G11, built in P4)")
    return run_single_call(config, items, backend, ps, values, thresholds, k_max, examples)
