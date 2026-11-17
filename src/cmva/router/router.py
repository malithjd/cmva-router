"""Load a trained router and route questions exactly as in training (temperature + chosen k-policy)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from cmva.router.policies import make_policies, select
from cmva.utils import Runtime, get_runtime, load_json, sigmoid


class Router:
    def __init__(self, model, tok, config: dict, rt: Runtime):
        self.model, self.tok, self.config, self.rt = model.to(rt.device).eval(), tok, config, rt
        self.values = config["values"]
        self.T = np.asarray(config["temperature"])
        self.policies = make_policies(config["thresholds"], config["entropy_cutoffs"], config.get("k_max", 3))

    @classmethod
    def from_dir(cls, path: str | Path, rt: Runtime | None = None) -> Router:
        path = Path(path)
        rt = rt or get_runtime()
        tok = AutoTokenizer.from_pretrained(path / "model")
        model = AutoModelForSequenceClassification.from_pretrained(path / "model")
        return cls(model, tok, load_json(path / "router_config.json"), rt)

    @torch.no_grad()
    def predict_proba(self, questions: list[str], batch_size: int = 64) -> np.ndarray:
        out = []
        for k in range(0, len(questions), batch_size):
            enc = self.tok(list(questions[k:k + batch_size]), truncation=True, max_length=self.config["max_len"],
                           padding=True, return_tensors="pt")
            enc = {n: t.to(self.rt.device) for n, t in enc.items() if n in ("input_ids", "attention_mask")}
            with self.rt.autocast():
                out.append(self.model(**enc).logits.float().cpu().numpy())
        return sigmoid(np.concatenate(out) / self.T)

    def route(self, questions: list[str], policy: str | None = None) -> list[dict]:
        P = self.predict_proba(questions)
        chosen = select(P, **self.policies[policy or self.config["k_policy"]])
        return [{"question": q,
                 "scores": {v: round(float(x), 4) for v, x in zip(self.values, p)},
                 "routed": [self.values[j] for j in sorted(S, key=lambda j: -p[j])]}
                for q, p, S in zip(questions, P, chosen)]
