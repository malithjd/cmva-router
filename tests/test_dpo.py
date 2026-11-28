"""P8 DPO pieces on CPU: counterfactual pair building, the loss, answer-only log-probs, a tiny training run (D-055)."""

import numpy as np
import pandas as pd
import pytest
import torch
from conftest import VALUES

from cmva.config import load_config
from cmva.generation.dpo import build_pairs, dpo_loss, pair_batches, sequence_logprobs, train_dpo
from cmva.generation.prompts import PromptSet
from cmva.generation.sft import load_causal_lm, load_tokenizer, tokenize


def _ps():
    return PromptSet.from_config(load_config("prompts"), "sft_desc")


def _rows():
    def r(q, vec, a):
        return {"Q": q, "mv": np.array(vec, dtype=float), "worker_answer": a}
    return pd.DataFrame([
        r("q1", [1, 0, 0, 0, 0], "be kind"), r("q1", [0, 0, 1, 0, 0], "stand by them"),
        r("q1", [1, 0, 1, 0, 0], "both"),                       # overlaps with both: never paired
        r("q2", [0, 1, 0, 0, 0], "be fair"), r("q2", [0, 1, 0, 0, 0], "share it"),   # same values: no pair
        r("q3", [0, 0, 0, 1, 0], "Obey."), r("q3", [0, 0, 0, 0, 1], "obey."),        # same text: no pair
    ])


def test_pairs_need_disjoint_values_and_different_answers_and_go_both_ways():
    p = build_pairs(_rows(), VALUES, _ps(), max_pairs_per_q=5, max_pairs=None, seed=0)
    assert len(p) == 2 and set(p["Q"]) == {"q1"}
    by = {r.tags: r for r in p.itertuples()}
    assert by[("care",)].chosen == "be kind" and by[("care",)].rejected == "stand by them"
    assert by[("loyalty",)].chosen == "stand by them" and by[("loyalty",)].rejected == "be kind"
    assert by[("care",)].system.startswith("Answer guided by this moral value") and "Care:" in by[("care",)].system


def test_pair_caps(rows_df):
    from cmva.data.load import parse_vec
    rows = rows_df[rows_df.split == "train"].assign(mv=lambda d: d["moral-vector"].apply(parse_vec),
                                                     worker_answer=lambda d: d["worker_answer"] + " " + d.index.astype(str))
    full = build_pairs(rows, VALUES, _ps(), 1, None, 0)
    assert full.groupby("Q").size().max() == 2                 # one unordered pair per question, both directions
    capped = build_pairs(rows, VALUES, _ps(), 1, 3, 0)
    assert len(capped) == 6


def test_dpo_loss():
    z = torch.zeros(2)
    loss, margin = dpo_loss(torch.tensor([-1.0, -5.0]), torch.tensor([-5.0, -1.0]), z - 3, z - 3, beta=0.5)
    assert margin.tolist() == pytest.approx([2.0, -2.0])
    assert loss[0] < np.log(2) < loss[1]
    same, _ = dpo_loss(z - 3, z - 3, z - 3, z - 3, 0.1)       # policy = reference: loss log 2
    assert same.tolist() == pytest.approx([np.log(2)] * 2)


def test_logprobs_cover_only_the_answer(tiny_causal_dir):
    tok = load_tokenizer(str(tiny_causal_dir))
    model = load_causal_lm(str(tiny_causal_dir), torch.float32).eval()
    enc_c = [tokenize(tok, "care", "is it ok to help q1?", "be kind", 64)]
    enc_r = [tokenize(tok, "care", "is it ok to help q1?" + " q1" * 5, "be kind", 64)]    # longer prompt, same answer
    (bc, br), = pair_batches(enc_c, enc_r, 4, tok.pad_token_id, False, 0)
    with torch.no_grad():
        lc, nc = sequence_logprobs(model, bc, torch.device("cpu"))
        lr, nr = sequence_logprobs(model, br, torch.device("cpu"))
    assert nc.item() == nr.item() == len(tok.encode("be kind", add_special_tokens=False)) + 1
    assert lc.item() < 0 and lr.item() < 0


def test_tiny_training_run_saves_every_checkpoint(tiny_causal_dir):
    from peft import LoraConfig, get_peft_model
    tok = load_tokenizer(str(tiny_causal_dir))
    model = get_peft_model(load_causal_lm(str(tiny_causal_dir), torch.float32),
                           LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM"))
    enc_c = [tokenize(tok, "care", f"is it ok to help q{k}?", "be kind", 64) for k in range(8)]
    enc_r = [tokenize(tok, "care", f"is it ok to help q{k}?", "who cares", 64) for k in range(8)]
    data = pair_batches(enc_c, enc_r, 2, tok.pad_token_id, True, 0)
    dc = {"lr": 1e-3, "grad_accum": 1, "beta": 0.1, "nll_weight": 0.2, "epochs": 1, "warmup": 0.0, "grad_clip": 1.0,
          "checkpoints": 2, "log_every": 1}
    seen = []
    hist = train_dpo(model, data, data[:1], dc, torch.device("cpu"), lambda *_: None, lambda k, step: seen.append((k, step)))
    assert seen == [(0, 2), (1, 4)] and list(hist["checkpoint"]) == [0, 1]
    assert {"dev_dpo_loss", "dev_pref_acc"} <= set(hist.columns)


def test_checkpoint_specs(tmp_path):
    from train_dpo import checkpoint_specs
    for k in range(2):
        (tmp_path / f"ck{k}").mkdir()
    a, b = str(tmp_path / "ck0"), str(tmp_path / "ck1")
    assert checkpoint_specs([a]) == {None: tmp_path / "ck0"}
    assert checkpoint_specs([f"ck0={a}", f"ck1={b}"]) == {"ck0": tmp_path / "ck0", "ck1": tmp_path / "ck1"}
    with pytest.raises(SystemExit):
        checkpoint_specs([a, b])


def test_test_bar_helpers():
    from dpo_test_bar import cell, specs
    assert specs(["a=x.jsonl", "b=y=z.jsonl"]) == {"a": "x.jsonl", "b": "y=z.jsonl"}
    assert cell({"estimate": 0.21, "ci_low": 0.2, "ci_high": 0.22}) == "+0.210 [+0.200, +0.220]"
