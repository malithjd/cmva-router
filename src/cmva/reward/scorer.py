"""Scorers for generated answers.

RewardModel            (question, answer) -> P(answer follows value v); with a profile c this gives rᵀc (D-014).
                       Measured in D-025: its five outputs are one general score, not value-specific.
ValueExpressionModel   answer -> P(answer expresses value v), trained on human revisions (D-026);
                       with a profile c this gives the value match.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from transformers import AutoTokenizer

from cmva.training import load_encoder
from cmva.utils import Runtime, get_runtime, load_json


def profile_score(R: np.ndarray, C: np.ndarray) -> np.ndarray:
    """rᵀc per answer: value rewards weighted by the moral profile, normalised by Σc so profiles compare."""
    R, C = np.atleast_2d(R), np.atleast_2d(C).astype(float)
    return (R * C).sum(1) / np.clip(C.sum(1), 1e-12, None)


def value_match(E: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Value-specific alignment per answer: mean expression score on the profile's values minus the mean on the
    other values (range -1..1; 0 = the answer expresses on- and off-profile values equally). Subtracting the
    off-profile part is what stops "mention every value" from scoring well. A profile with all five values has
    no off-profile part, so its match is the on-profile mean."""
    E, C = np.atleast_2d(E), np.atleast_2d(C).astype(float)
    off_w = 1.0 - C
    on = (E * C).sum(1) / np.clip(C.sum(1), 1e-12, None)
    off = (E * off_w).sum(1) / np.clip(off_w.sum(1), 1e-12, None)
    return on - np.where(off_w.sum(1) > 1e-9, off, 0.0)


class RewardModel:
    CONFIG_NAME = "reward_config.json"

    def __init__(self, model, tok, config: dict, rt: Runtime):
        self.model, self.tok, self.config, self.rt = model.to(rt.device).eval(), tok, config, rt
        self.values = config["values"]

    @classmethod
    def from_dir(cls, path: str | Path, rt: Runtime | None = None) -> RewardModel:
        path = Path(path)
        rt = rt or get_runtime()
        tok = AutoTokenizer.from_pretrained(path / "model")
        model = load_encoder(str(path / "model"))
        return cls(model, tok, load_json(path / cls.CONFIG_NAME), rt)

    def _encode(self, questions: list[str], responses: list[str]):
        """config["input"]: "pair" = (question, answer) as a text pair; "answer" = the answer alone."""
        kw = {"truncation": True, "max_length": self.config["max_len"], "padding": True, "return_tensors": "pt"}
        if self.config.get("input", "pair") == "answer":
            return self.tok(responses, **kw)
        return self.tok(list(questions), responses, **kw)

    @torch.no_grad()
    def score(self, questions: list[str], responses: list[str], batch_size: int = 64) -> np.ndarray:
        assert len(questions) == len(responses)
        out = []
        for k in range(0, len(questions), batch_size):
            enc = self._encode(questions[k:k + batch_size], [str(r) for r in responses[k:k + batch_size]])
            enc = {n: t.to(self.rt.device) for n, t in enc.items() if n in ("input_ids", "attention_mask")}
            with self.rt.autocast():
                out.append(torch.sigmoid(self.model(**enc).logits.float()).cpu().numpy())
        return np.concatenate(out) if out else np.zeros((0, len(self.values)))

    __call__ = score


class ValueExpressionModel(RewardModel):
    """Same interface as RewardModel; score(questions, answers) -> P(answer expresses value v)."""
    CONFIG_NAME = "value_expr_config.json"
