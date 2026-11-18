"""Prompt composition. All text lives in configs/prompts.yaml (one block per version) so G12 can tune it on dev."""

from __future__ import annotations

from dataclasses import dataclass

Messages = list[dict[str, str]]


@dataclass(frozen=True)
class PromptSet:
    version: str
    values: dict[str, str]
    single: str
    ranked: str
    equal: str
    style: str
    aggregator_system: str
    aggregator_user: str
    few_shot_header: str
    show_weights: bool = False        # print each value's routing weight as a percentage (G12 round 3)
    ignore_weights: bool = False      # list the values without ranking them (the SFT tags, D-044)
    none: str = ""                    # system prompt when no value is given (B0; SFT only)

    @classmethod
    def from_config(cls, cfg: dict, version: str | None = None) -> PromptSet:
        version = version or cfg["prompts"]["version"]
        block = resolve_version(cfg["prompts"]["versions"], version)
        return cls(version=version, **{k: block[k] for k in cls.__dataclass_fields__ if k != "version" and k in block})


def resolve_version(versions: dict, name: str, _seen: tuple = ()) -> dict:
    """A version may name a `base` version and override some of its fields (`values` is merged per value)."""
    assert name not in _seen, f"prompt versions form a cycle: {' -> '.join((*_seen, name))}"
    block = dict(versions[name])
    base = block.pop("base", None)
    if base is None:
        return block
    out = resolve_version(versions, base, (*_seen, name))
    for k, v in block.items():
        out[k] = {**out[k], **v} if k == "values" else v
    return out


def ranked(weights: dict[str, float]) -> list[str]:
    """Values with weight > 0, heaviest first (ties keep the given order)."""
    return [v for v, w in sorted(weights.items(), key=lambda kv: -kv[1]) if w > 0]


def compose_system_prompt(weights: dict[str, float], ps: PromptSet, examples: list[tuple[str, str]] | None = None) -> str:
    """System prompt for one generator call. The weights decide which values appear and in which order;
    equal weights get the "all equally important" wording. `examples` adds a few-shot block (G11)."""
    order = ranked(weights)
    if not order:
        assert ps.none, f"prompt version {ps.version} has no text for 'no values' (B0 needs the sft prompts)"
        return "\n".join([ps.none, "", ps.style]).rstrip()
    equal = ps.ignore_weights or len({round(weights[v], 6) for v in order}) == 1
    head = ps.single if len(order) == 1 else (ps.equal if equal else ps.ranked)
    parts = [head, *[f"- {ps.values[v]}" + (f" ({weights[v]:.0%})" if ps.show_weights else "") for v in order]]
    if examples:
        parts += ["", ps.few_shot_header, *[f"Q: {q}\nA: {a}" for q, a in examples]]
    parts += ["", ps.style]
    return "\n".join(parts).rstrip()


def chat(system: str, user: str) -> Messages:
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def aggregator_messages(question: str, profile: dict[str, float], drafts: dict[str, str], ps: PromptSet) -> Messages:
    """A1's sixth call: the question, the profile's values (most important first) and the five agents' drafts."""
    lines = "\n".join(f"- ({v}) {text.strip()}" for v, text in drafts.items())
    user = ps.aggregator_user.format(question=question, profile=", ".join(ranked(profile)), drafts=lines)
    return chat(f"{ps.aggregator_system}\n\n{ps.style}", user)
