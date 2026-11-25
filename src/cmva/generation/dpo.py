"""P8: contrastive value training with DPO on MIC's counterfactual revisions (D-055).

MIC often has several human revisions of the same question, each written to follow a different rule of thumb. When
two revisions of one question follow rules with DISJOINT value sets, each is the better answer for its own values:
  prompt = (system prompt for values T_a, question)   chosen = revision for T_a   rejected = revision for T_b
Both directions of a pair are used, so the same answer is "chosen" under its own values and "rejected" under the
other's: the only thing that separates them is the value prompt, which is what the model must learn to follow.

Loss (Rafailov et al. 2023) plus a small NLL term on the chosen answer to keep MIC's answer style:
  L = -log σ(β [(log π(c) - log π_ref(c)) - (log π(r) - log π_ref(r))]) + α · NLL(c)/tokens
The reference policy is the SFT model (sft2) itself: training adds a fresh LoRA on top of the merged sft2 weights,
and π_ref is the same network with that LoRA switched off.
"""

from __future__ import annotations

import itertools
import random
import time

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F

from cmva.generation.prompts import PromptSet, compose_system_prompt
from cmva.generation.sft import Batch, batches


def build_pairs(rows: pd.DataFrame, values: list[str], ps: PromptSet, max_pairs_per_q: int, max_pairs: int | None,
                seed: int) -> pd.DataFrame:
    """Preference examples (Q, system, chosen, rejected) from same-question revisions with disjoint value sets.
    At most `max_pairs_per_q` unordered pairs per question (so prolific questions do not dominate), then at most
    `max_pairs` unordered pairs in total; each kept pair yields both directions."""
    rng = random.Random(seed)
    d = rows.assign(answer=rows["worker_answer"].astype(str).str.strip(),
                    tags=rows["mv"].apply(lambda m: tuple(v for v, x in zip(values, m) if x > 0)))
    d = d[(d["answer"] != "") & (d["tags"].str.len() > 0)].drop_duplicates(["Q", "answer", "tags"])
    pairs = []
    for q, g in d.groupby("Q", sort=True):
        cand = [(a, b) for a, b in itertools.combinations(list(zip(g["tags"], g["answer"])), 2)
                if not set(a[0]) & set(b[0]) and a[1].lower() != b[1].lower()]
        rng.shuffle(cand)
        pairs += [(q, a, b) for a, b in cand[:max_pairs_per_q]]
    rng.shuffle(pairs)
    if max_pairs:
        pairs = pairs[:max_pairs]
    out = []
    for q, a, b in pairs:
        for (tc, c), (_, r) in ((a, b), (b, a)):
            out.append({"Q": q, "tags": tc, "system": compose_system_prompt({v: 1.0 for v in tc}, ps), "chosen": c, "rejected": r})
    return pd.DataFrame(out, columns=["Q", "tags", "system", "chosen", "rejected"])


def pair_batches(enc_c: list, enc_r: list, batch_size: int, pad_id: int, shuffle: bool, seed: int) -> list[tuple[Batch, Batch]]:
    """Batches of (chosen, rejected) with the same example order in both halves."""
    order = list(range(len(enc_c)))
    if shuffle:
        random.Random(seed).shuffle(order)
    out = []
    for k in range(0, len(order), batch_size):
        idx = order[k:k + batch_size]
        bc = batches([enc_c[i] for i in idx], len(idx), pad_id, False, seed)[0]
        br = batches([enc_r[i] for i in idx], len(idx), pad_id, False, seed)[0]
        out.append((bc, br))
    return out


def sequence_logprobs(model, b: Batch, device) -> tuple[torch.Tensor, torch.Tensor]:
    """Sum of log p(answer token) per sequence, and the number of answer tokens (labels != -100)."""
    logits = model(input_ids=b.input_ids.to(device), attention_mask=b.attention_mask.to(device)).logits[:, :-1].float()
    labels = b.labels[:, 1:].to(device)
    mask = labels != -100
    lp = torch.gather(F.log_softmax(logits, -1), 2, labels.clamp(min=0).unsqueeze(-1)).squeeze(-1)
    return (lp * mask).sum(1), mask.sum(1)


def dpo_loss(pc: torch.Tensor, pr: torch.Tensor, rc: torch.Tensor, rr: torch.Tensor, beta: float) -> tuple[torch.Tensor, torch.Tensor]:
    """Per-example DPO loss and the implicit reward margin β[(pc - rc) - (pr - rr)]."""
    margin = beta * ((pc - rc) - (pr - rr))
    return -F.logsigmoid(margin), margin


@torch.no_grad()
def eval_pairs(model, data: list[tuple[Batch, Batch]], device, beta: float) -> dict:
    """Mean DPO loss and preference accuracy (margin > 0) on held-out pairs."""
    model.eval()
    losses, acc = [], []
    for bc, br in data:
        pc, _ = sequence_logprobs(model, bc, device)
        pr, _ = sequence_logprobs(model, br, device)
        with model.disable_adapter():
            rc, _ = sequence_logprobs(model, bc, device)
            rr, _ = sequence_logprobs(model, br, device)
        loss, margin = dpo_loss(pc, pr, rc, rr, beta)
        losses += loss.tolist()
        acc += (margin > 0).float().tolist()
    model.train()
    return {"dev_dpo_loss": float(np.mean(losses)), "dev_pref_acc": float(np.mean(acc))}


def train_dpo(model, train: list, dev: list, dc: dict, device, log=print, on_checkpoint=None):
    """AdamW on the new LoRA, linear warmup/decay, bf16 autocast on GPU. Calls on_checkpoint(k, step) at each of
    dc['checkpoints'] evenly spaced points (the last one at the end). Returns the history."""
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=float(dc["lr"]), weight_decay=0.0)
    accum, beta, alpha = int(dc["grad_accum"]), float(dc["beta"]), float(dc["nll_weight"])
    total = max(1, (len(train) // accum) * int(dc["epochs"]))   # trailing micro-batches of an epoch are dropped
    warm = int(float(dc["warmup"]) * total)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: (s + 1) / max(warm, 1) if s < warm else max(0.0, (total - s) / max(total - warm, 1)))
    marks = {round(total * (k + 1) / int(dc["checkpoints"])): k for k in range(int(dc["checkpoints"]))}
    amp = torch.autocast("cuda", dtype=torch.bfloat16, enabled=device.type == "cuda")
    hist, step, t0, run = [], 0, time.time(), {"loss": [], "acc": []}
    model.train()
    for _ in range(int(dc["epochs"])):
        for k, (bc, br) in enumerate(train, 1):
            with amp:
                with torch.no_grad(), model.disable_adapter():
                    rc, _ = sequence_logprobs(model, bc, device)
                    rr, _ = sequence_logprobs(model, br, device)
                pc, nc = sequence_logprobs(model, bc, device)
                pr, _ = sequence_logprobs(model, br, device)
            loss, margin = dpo_loss(pc, pr, rc, rr, beta)
            total_loss = (loss.mean() + alpha * (-pc / nc.clamp(min=1)).mean()) / accum
            if not torch.isfinite(total_loss):
                raise FloatingPointError("DPO loss is NaN/inf")
            total_loss.backward()
            run["loss"].append(float(loss.mean()))
            run["acc"].append(float((margin > 0).float().mean()))
            if k % accum == 0:
                torch.nn.utils.clip_grad_norm_(params, float(dc["grad_clip"]))
                opt.step(), sched.step(), opt.zero_grad()
                step += 1
                if step % int(dc["log_every"]) == 0:
                    log(f"  step {step}/{total} | dpo loss {np.mean(run['loss'][-100:]):.4f} | pref acc {np.mean(run['acc'][-100:]):.3f}")
                if step in marks:
                    ev = eval_pairs(model, dev, device, beta)
                    hist.append({"checkpoint": marks[step], "step": step, **ev,
                                 "train_dpo_loss": float(np.mean(run["loss"][-100:])), "minutes": round((time.time() - t0) / 60, 1)})
                    log(f"checkpoint {marks[step]} at step {step}: {hist[-1]}")
                    if on_checkpoint:
                        on_checkpoint(marks[step], step)
    return pd.DataFrame(hist)
