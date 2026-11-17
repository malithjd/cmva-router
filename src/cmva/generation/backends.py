"""Generator backends. All take a batch of chat conversations and return one Completion per conversation.

MockBackend        tests: deterministic text, records every call
VLLMOffline        vLLM's offline Python API on the GPU VM (D-018)
OpenAICompatible   any OpenAI-compatible endpoint (GENERATOR_BASE_URL / GENERATOR_API_KEY / GENERATOR_MODEL)
"""

from __future__ import annotations

import os
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Protocol

from cmva.generation.prompts import Messages


@dataclass
class Completion:
    text: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    latency_s: float | None = None        # wall time of the call that produced it, shared across a batch


class Backend(Protocol):
    name: str

    def generate(self, conversations: list[Messages]) -> list[Completion]: ...


@dataclass
class MockBackend:
    """Answers "[<first words of the system prompt>] <question>"; `calls` holds every batch it was given."""
    name: str = "mock"
    calls: list[list[Messages]] = field(default_factory=list)

    def generate(self, conversations: list[Messages]) -> list[Completion]:
        self.calls.append(conversations)
        out = []
        for conv in conversations:
            system = next((m["content"] for m in conv if m["role"] == "system"), "")
            user = [m["content"] for m in conv if m["role"] == "user"][-1]      # the last turn is the real request
            out.append(Completion(f"[{' '.join(system.split()[:6])}] {user[:60]}", len(system.split()) + len(user.split()), 8, 0.01))
        return out

    @property
    def n_calls(self) -> int:
        return sum(len(batch) for batch in self.calls)


class VLLMOffline:
    """vLLM offline batch generation. `chat_template_kwargs` is where a model's thinking mode is switched off
    (e.g. {"enable_thinking": False}); it is passed to the chat template unchanged."""

    def __init__(self, model: str, max_tokens: int, temperature: float = 0.0, chat_template_kwargs: dict | None = None,
                 seed: int = 42, **engine_kwargs):
        from vllm import LLM, SamplingParams
        self.name, self.kwargs = model, chat_template_kwargs or {}
        self.llm = LLM(model=model, seed=seed, **engine_kwargs)
        self.params = SamplingParams(temperature=temperature, max_tokens=max_tokens, seed=seed)

    def generate(self, conversations: list[Messages]) -> list[Completion]:
        t0 = time.perf_counter()
        outputs = self.llm.chat(conversations, self.params, chat_template_kwargs=self.kwargs, use_tqdm=False)
        dt = time.perf_counter() - t0
        return [Completion(o.outputs[0].text.strip(), len(o.prompt_token_ids or []), len(o.outputs[0].token_ids), dt)
                for o in outputs]


class OpenAICompatible:
    def __init__(self, model: str | None = None, max_tokens: int = 64, temperature: float = 0.0, concurrency: int = 16,
                 timeout_s: float = 60, base_url: str | None = None, api_key: str | None = None):
        from openai import OpenAI
        self.name = model or os.environ["GENERATOR_MODEL"]
        self.client = OpenAI(base_url=base_url or os.environ["GENERATOR_BASE_URL"],
                             api_key=api_key or os.getenv("GENERATOR_API_KEY") or "none", timeout=timeout_s)
        self.max_tokens, self.temperature, self.concurrency = max_tokens, temperature, concurrency

    def _one(self, conv: Messages) -> Completion:
        t0 = time.perf_counter()
        r = self.client.chat.completions.create(model=self.name, messages=conv, max_tokens=self.max_tokens,
                                                temperature=self.temperature)
        usage = r.usage
        return Completion((r.choices[0].message.content or "").strip(), getattr(usage, "prompt_tokens", None),
                          getattr(usage, "completion_tokens", None), time.perf_counter() - t0)

    def generate(self, conversations: list[Messages]) -> list[Completion]:
        with ThreadPoolExecutor(self.concurrency) as pool:
            return list(pool.map(self._one, conversations))
