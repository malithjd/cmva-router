"""P7: value-conditioned supervised fine-tuning of the generator (D-044).

Each MIC train row becomes one chat: system = the row's value tags (composed with the `sft` prompt version, exactly as
at inference), user = the question, assistant = the human revision. Loss on the assistant tokens only. LoRA adapters
are trained; the best adapter on a fixed dev subset is kept and can be merged into the base model for vLLM.
"""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from cmva.generation.prompts import PromptSet, chat, compose_system_prompt


def build_examples(rows: pd.DataFrame, values: list[str], ps: PromptSet, tag_dropout: float, seed: int) -> pd.DataFrame:
    """One example per (Q, revision, value set). A share `tag_dropout` of them gets no tags (unconditional)."""
    rng = random.Random(seed)
    d = rows.assign(answer=rows["worker_answer"].astype(str).str.strip(),
                    tags=rows["mv"].apply(lambda m: tuple(v for v, x in zip(values, m) if x > 0)))
    d = d[d["answer"] != ""].drop_duplicates(["Q", "answer", "tags"]).reset_index(drop=True)
    d["tags"] = [() if rng.random() < tag_dropout else t for t in d["tags"]]
    d["system"] = [compose_system_prompt({v: 1.0 for v in t}, ps) for t in d["tags"]]
    return d[["Q", "answer", "tags", "system"]]


def _ids(x) -> list[int]:
    """apply_chat_template may return a list or a BatchEncoding, depending on the tokenizer class."""
    if isinstance(x, dict) or hasattr(x, "keys"):
        x = x["input_ids"]
    return list(x[0]) if x and isinstance(x[0], list) else list(x)


def tokenize(tok, system: str, question: str, answer: str, max_len: int) -> tuple[list[int], list[int]]:
    """input_ids and labels (-100 on the prompt): the chat template renders the prompt up to the assistant turn, then
    the answer's tokens and EOS are appended. (Mistral's tokenizer refuses to render a chat that ends with an assistant
    message, so the full conversation is never rendered.) Truncates the prompt side first; the answer is kept."""
    prompt = _ids(tok.apply_chat_template(chat(system, question), add_generation_prompt=True, tokenize=True))
    answer_ids = _ids(tok.encode(answer, add_special_tokens=False)) + [tok.eos_token_id]
    full = prompt + answer_ids
    labels = [-100] * len(prompt) + answer_ids
    if len(full) > max_len:
        cut = len(full) - max_len
        full, labels = full[cut:], labels[cut:]
    return full, labels


@dataclass
class Batch:
    input_ids: torch.Tensor
    attention_mask: torch.Tensor
    labels: torch.Tensor


def batches(encoded: list[tuple[list[int], list[int]]], batch_size: int, pad_id: int, shuffle: bool, seed: int) -> list[Batch]:
    """Length-bucketed batches (shuffled across buckets) to keep padding low."""
    idx = list(range(len(encoded)))
    rng = random.Random(seed)
    if shuffle:
        rng.shuffle(idx)
    chunks = [sorted(idx[k:k + batch_size * 50], key=lambda i: len(encoded[i][0])) for k in range(0, len(idx), batch_size * 50)]
    out = []
    for ch in chunks:
        for k in range(0, len(ch), batch_size):
            group = [encoded[i] for i in ch[k:k + batch_size]]
            n = max(len(x) for x, _ in group)
            ids = torch.full((len(group), n), pad_id, dtype=torch.long)
            lab = torch.full((len(group), n), -100, dtype=torch.long)
            att = torch.zeros((len(group), n), dtype=torch.long)
            for j, (x, y) in enumerate(group):
                ids[j, :len(x)], lab[j, :len(y)], att[j, :len(x)] = torch.tensor(x), torch.tensor(y), 1
            out.append(Batch(ids, att, lab))
    if shuffle:
        rng.shuffle(out)
    return out


def load_causal_lm(name: str, dtype: torch.dtype):
    """Text-only causal LMs load with AutoModelForCausalLM; Mistral3 (vision + text) needs the image-text class."""
    from transformers import AutoModelForCausalLM, AutoModelForImageTextToText
    try:
        return AutoModelForCausalLM.from_pretrained(name, dtype=dtype)
    except (ValueError, KeyError):
        return AutoModelForImageTextToText.from_pretrained(name, dtype=dtype)


def load_tokenizer(name: str):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(name)
    if getattr(tok, "pad_token_id", None) is None:
        tok.pad_token = tok.eos_token
    return tok


@torch.no_grad()
def eval_loss(model, data: list[Batch], device) -> float:
    model.eval()
    tot, n = 0.0, 0
    for b in data:
        out = model(input_ids=b.input_ids.to(device), attention_mask=b.attention_mask.to(device), labels=b.labels.to(device))
        k = int((b.labels[:, 1:] != -100).sum())
        tot, n = tot + float(out.loss) * k, n + k
    model.train()
    return tot / max(n, 1)


def train_lora(model, train: list[Batch], dev: list[Batch], sc: dict, device, log=print):
    """AdamW on the LoRA parameters, linear warmup/decay, bf16 autocast on GPU. Returns (best LoRA state, history)."""
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=float(sc["lr"]), weight_decay=float(sc["weight_decay"]))
    accum, epochs = int(sc["grad_accum"]), int(sc["epochs"])
    total = max(1, math.ceil(len(train) / accum) * epochs)
    warm = int(float(sc["warmup"]) * total)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: (s + 1) / max(warm, 1) if s < warm else max(0.0, (total - s) / max(total - warm, 1)))
    amp = torch.autocast("cuda", dtype=torch.bfloat16, enabled=device.type == "cuda")
    best, best_state, hist, step, t0, running = float("inf"), None, [], 0, time.time(), []

    def checkpoint():
        nonlocal best, best_state
        loss = eval_loss(model, dev, device)
        hist.append({"step": step, "dev_loss": loss, "train_loss": float(np.mean(running[-100:])) if running else np.nan,
                     "minutes": round((time.time() - t0) / 60, 1)})
        log(f"step {step}/{total} | dev loss {loss:.4f} | train {hist[-1]['train_loss']:.4f} | {hist[-1]['minutes']} min")
        if loss < best:
            best = loss
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items() if "lora_" in k}

    model.train()
    for _ in range(epochs):
        for k, b in enumerate(train, 1):
            with amp:
                out = model(input_ids=b.input_ids.to(device), attention_mask=b.attention_mask.to(device), labels=b.labels.to(device))
            loss = out.loss.float() / accum
            if not torch.isfinite(loss):
                raise FloatingPointError("SFT loss is NaN/inf")
            loss.backward()
            running.append(float(loss) * accum)
            if k % accum == 0:
                torch.nn.utils.clip_grad_norm_(params, float(sc["grad_clip"]))
                opt.step(), sched.step(), opt.zero_grad()
                step += 1
                if step % int(sc["log_every"]) == 0:
                    log(f"  step {step}/{total} | train loss {np.mean(running[-100:]):.4f}")
                if step % int(sc["eval_every"]) == 0:
                    checkpoint()
    checkpoint()
    return best_state, pd.DataFrame(hist)


# Files of the base repo that must never replace the merged model's own: its config and weight index describe the
# merged HF-format weights, and params.json would make vLLM read the directory as Mistral's native format.
KEEP_MERGED = {"config.json", "model.safetensors.index.json", "params.json"}


def copy_support_files(src: str | Path, dst: str | Path) -> list[str]:
    """Copy processor, tokenizer and chat-template files from the base snapshot `src` into the merged model `dst`
    when `dst` lacks them (vLLM needs the image-processor config of a multimodal model; seen live, D-046)."""
    import shutil
    src, dst = Path(src), Path(dst)
    copied = []
    for f in sorted(src.iterdir()):
        if f.is_file() and f.suffix != ".safetensors" and f.name not in KEEP_MERGED and not (dst / f.name).exists():
            shutil.copy2(f, dst / f.name)
            copied.append(f.name)
    return copied
