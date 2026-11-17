"""Value reward model: (question, answer) -> P(answer follows value v) for each value, and rᵀc."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from cmva.utils import Runtime, get_runtime, load_json


def profile_score(R: np.ndarray, C: np.ndarray) -> np.ndarray:
    """rᵀc per answer: value rewards weighted by the moral profile, normalised by Σc so profiles compare."""
    R, C = np.atleast_2d(R), np.atleast_2d(C).astype(float)
    return (R * C).sum(1) / np.clip(C.sum(1), 1e-12, None)


class RewardModel:
    def __init__(self, model, tok, config: dict, rt: Runtime):
        self.model, self.tok, self.config, self.rt = model.to(rt.device).eval(), tok, config, rt
        self.values = config["values"]

    @classmethod
    def from_dir(cls, path: str | Path, rt: Runtime | None = None) -> RewardModel:
        path = Path(path)
        rt = rt or get_runtime()
        tok = AutoTokenizer.from_pretrained(path / "model")
        model = AutoModelForSequenceClassification.from_pretrained(path / "model")
        return cls(model, tok, load_json(path / "reward_config.json"), rt)

    @torch.no_grad()
    def score(self, questions: list[str], responses: list[str], batch_size: int = 64) -> np.ndarray:
        assert len(questions) == len(responses)
        out = []
        for k in range(0, len(questions), batch_size):
            enc = self.tok(list(questions[k:k + batch_size]), [str(r) for r in responses[k:k + batch_size]],
                           truncation=True, max_length=self.config["max_len"], padding=True, return_tensors="pt")
            enc = {n: t.to(self.rt.device) for n, t in enc.items() if n in ("input_ids", "attention_mask")}
            with self.rt.autocast():
                out.append(torch.sigmoid(self.model(**enc).logits.float()).cpu().numpy())
        return np.concatenate(out) if out else np.zeros((0, len(self.values)))

    __call__ = score
