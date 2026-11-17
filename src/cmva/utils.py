"""Small shared helpers: seeding, device/mixed precision, logging, JSON IO."""

from __future__ import annotations

import json
import logging
import random
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


@dataclass
class Runtime:
    device: torch.device
    use_amp: bool
    amp_dtype: torch.dtype

    def autocast(self):
        return torch.autocast("cuda", dtype=self.amp_dtype, enabled=self.use_amp)

    @property
    def needs_scaler(self) -> bool:
        """fp16 needs gradient scaling; bf16 has fp32's exponent range and does not."""
        return self.use_amp and self.amp_dtype == torch.float16

    def describe(self) -> str:
        precision = str(self.amp_dtype).replace("torch.", "") if self.use_amp else "fp32"
        name = torch.cuda.get_device_name(0) if self.device.type == "cuda" else self.device.type
        return f"{name} | {precision}"


def get_runtime(mixed_precision: bool = True) -> Runtime:
    """cuda > mps > cpu. bf16 on Ampere or newer (L4, A100, G4, H100); fp16 on T4; fp32 elsewhere."""
    if torch.cuda.is_available():
        device = torch.device("cuda")
        bf16 = torch.cuda.get_device_capability()[0] >= 8
        return Runtime(device, mixed_precision, torch.bfloat16 if bf16 else torch.float16)
    if torch.backends.mps.is_available():
        return Runtime(torch.device("mps"), False, torch.float32)
    return Runtime(torch.device("cpu"), False, torch.float32)


def get_logger(name: str = "cmva") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%H:%M:%S"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-z))


def _to_jsonable(obj):
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return None if np.isnan(obj) else float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (set, tuple)):
        return list(obj)
    if isinstance(obj, Path):
        return str(obj)
    raise TypeError(f"not JSON serialisable: {type(obj)}")


def save_json(obj, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=_to_jsonable))


def load_json(path: str | Path):
    return json.loads(Path(path).read_text())
