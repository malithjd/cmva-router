"""Encoder fine-tuning shared by the router (single text, no mask) and the reward model (text pair, masked).

Loss: BCE with logits on soft targets, averaged over labeled entries only (mask). With an all-ones
mask this is exactly the router's plain soft-label BCE.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader
from transformers import AutoModelForSequenceClassification, get_linear_schedule_with_warmup

from cmva.utils import Runtime, sigmoid


@dataclass
class EncoderConfig:
    model_name: str
    max_len: int | str = "auto"
    max_len_cap: int = 256
    batch_size: int = 32
    epochs: int = 10
    lr: float = 1e-5
    warmup: float = 0.1
    weight_decay: float = 0.01
    grad_clip: float = 1.0
    log_every: int = 200

    @classmethod
    def from_dict(cls, d: dict) -> EncoderConfig:
        cfg = cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})
        for name in ("lr", "warmup", "weight_decay", "grad_clip"):
            setattr(cfg, name, float(getattr(cfg, name)))
        for name in ("batch_size", "epochs", "max_len_cap", "log_every"):
            setattr(cfg, name, int(getattr(cfg, name)))
        if cfg.max_len != "auto":
            cfg.max_len = int(cfg.max_len)
        return cfg


def auto_max_len(tok, texts_a, texts_b=None, cap: int = 256, quantile: float = 0.99,
                 sample: int = 5000, seed: int = 0) -> int:
    """Smallest multiple of 8 covering `quantile` of the (sampled) inputs, capped."""
    n = len(texts_a)
    take = np.random.default_rng(seed).choice(n, size=min(sample, n), replace=False)
    a = [texts_a[i] for i in take]
    b = [texts_b[i] for i in take] if texts_b is not None else None
    lens = np.array([len(x) for x in tok(a, b)["input_ids"]] if b else [len(x) for x in tok(a)["input_ids"]])
    return int(min(cap, np.ceil(np.quantile(lens, quantile) / 8) * 8))


def make_loader(tok, texts_a, labels: np.ndarray, mask: np.ndarray | None, max_len: int, batch_size: int,
                shuffle: bool, texts_b=None, seed: int = 0) -> DataLoader:
    enc = tok(list(texts_a), list(texts_b), truncation=True, max_length=max_len) if texts_b is not None \
        else tok(list(texts_a), truncation=True, max_length=max_len)
    mask = np.ones_like(labels, dtype=np.float32) if mask is None else mask
    items = [{"input_ids": enc["input_ids"][k], "attention_mask": enc["attention_mask"][k],
              "labels": labels[k].astype(np.float32), "mask": mask[k].astype(np.float32)} for k in range(len(labels))]

    def collate(batch):
        out = tok.pad([{k: b[k] for k in ("input_ids", "attention_mask")} for b in batch], return_tensors="pt")
        out["labels"] = torch.tensor(np.stack([b["labels"] for b in batch]))
        out["mask"] = torch.tensor(np.stack([b["mask"] for b in batch]))
        return out

    gen = torch.Generator().manual_seed(seed)
    return DataLoader(items, batch_size=batch_size, shuffle=shuffle, collate_fn=collate, generator=gen)


def masked_bce(logits: torch.Tensor, y: torch.Tensor, m: torch.Tensor) -> torch.Tensor:
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, y, reduction="none")
    return (loss * m).sum() / m.sum().clamp(min=1)


def soft_bce(P: np.ndarray, Y: np.ndarray, M: np.ndarray | None = None, eps: float = 1e-7) -> float:
    P = np.clip(P, eps, 1 - eps)
    loss = -(Y * np.log(P) + (1 - Y) * np.log(1 - P))
    if M is None:
        return float(loss.mean())
    return float((loss * M).sum() / max(M.sum(), 1))


def load_encoder(model_name: str, n_labels: int | None = None) -> torch.nn.Module:
    """Sequence-classification encoder with fp32 weights (D-022).

    `microsoft/deberta-v3-base` is stored in fp16 and transformers >= 5 keeps a checkpoint's stored precision,
    so a plain from_pretrained returns fp16 weights. AdamW on fp16 weights gives a NaN loss after one step, on
    any device. Mixed precision is applied by autocast at run time, never by storing the weights in half precision."""
    kwargs = {} if n_labels is None else {"num_labels": n_labels}
    return AutoModelForSequenceClassification.from_pretrained(model_name, **kwargs).float()


@torch.no_grad()
def predict_logits(model, dl: DataLoader, rt: Runtime) -> np.ndarray:
    model.eval()
    out = []
    for b in dl:
        with rt.autocast():
            logits = model(input_ids=b["input_ids"].to(rt.device), attention_mask=b["attention_mask"].to(rt.device)).logits
        out.append(logits.float().cpu().numpy())
    return np.concatenate(out)


def train_encoder(ec: EncoderConfig, n_labels: int, train_dl: DataLoader, dev_dl: DataLoader,
                  Y_dev: np.ndarray, M_dev: np.ndarray | None, rt: Runtime,
                  log: Callable[[str], None] = print) -> tuple[torch.nn.Module, pd.DataFrame, int]:
    """Fine-tune with AdamW + linear warmup/decay; keep the epoch with the lowest dev loss (early stopping)."""
    model = load_encoder(ec.model_name, n_labels).to(rt.device)
    opt = torch.optim.AdamW(model.parameters(), lr=ec.lr, weight_decay=ec.weight_decay)
    total = ec.epochs * len(train_dl)
    sched = get_linear_schedule_with_warmup(opt, int(ec.warmup * total), total)
    scaler = torch.amp.GradScaler("cuda", enabled=rt.needs_scaler)

    best_loss, best_state, best_epoch, history = float("inf"), None, 0, []
    for epoch in range(1, ec.epochs + 1):
        model.train()
        t0, running = time.time(), 0.0
        for step, b in enumerate(train_dl, 1):
            with rt.autocast():
                logits = model(input_ids=b["input_ids"].to(rt.device), attention_mask=b["attention_mask"].to(rt.device)).logits
            loss = masked_bce(logits.float(), b["labels"].to(rt.device), b["mask"].to(rt.device))
            opt.zero_grad()
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), ec.grad_clip)
            scaler.step(opt)
            scaler.update()
            sched.step()
            running += loss.item()
            if not np.isfinite(loss.item()):
                raise FloatingPointError("loss is NaN/inf — on a T4 try mixed precision off (--set runtime.mixed_precision=false)")
            if step % ec.log_every == 0:
                log(f"  epoch {epoch} | step {step}/{len(train_dl)} | train loss {running / step:.4f}")
        dev_loss = soft_bce(sigmoid(predict_logits(model, dev_dl, rt)), Y_dev, M_dev)
        history.append({"epoch": epoch, "train_loss": running / len(train_dl), "dev_loss": dev_loss,
                        "seconds": round(time.time() - t0, 1)})
        log(f"epoch {epoch}: train {running / len(train_dl):.4f} | dev {dev_loss:.4f} | {time.time() - t0:.0f}s")
        if dev_loss < best_loss:
            best_loss, best_epoch = dev_loss, epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    model.load_state_dict(best_state)
    log(f"best epoch {best_epoch} (dev loss {best_loss:.4f})")
    return model, pd.DataFrame(history), best_epoch
