"""Per-value temperature scaling (D-010): p = sigmoid(z / T_v), T fitted on dev by soft-label BCE.
Dividing by T keeps every ranking, so F1/top-1 barely move; only calibration (ECE, Brier) changes."""

from __future__ import annotations

import numpy as np
import torch

from cmva.utils import sigmoid


def fit_temperature(logits: np.ndarray, y_soft: np.ndarray, max_iter: int = 200) -> np.ndarray:
    z = torch.tensor(logits, dtype=torch.float32)
    y = torch.tensor(y_soft, dtype=torch.float32)
    log_T = torch.zeros(z.shape[1], requires_grad=True)          # T = exp(log_T) > 0
    opt = torch.optim.LBFGS([log_T], lr=0.1, max_iter=max_iter)
    bce = torch.nn.BCEWithLogitsLoss()

    def closure():
        opt.zero_grad()
        loss = bce(z / log_T.exp(), y)
        loss.backward()
        return loss

    opt.step(closure)
    return log_T.exp().detach().numpy()


def apply_temperature(logits: np.ndarray, T: np.ndarray) -> np.ndarray:
    return sigmoid(logits / np.asarray(T))
