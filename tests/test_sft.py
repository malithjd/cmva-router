"""P7 SFT pieces on CPU: example building, label masking, batching, the sft prompt text."""

import numpy as np
import pandas as pd
from conftest import VALUES

from cmva.config import load_config
from cmva.generation.prompts import PromptSet, compose_system_prompt
from cmva.generation.routing import routed_weights
from cmva.generation.sft import batches, build_examples, copy_support_files, load_tokenizer, tokenize


def _ps():
    return PromptSet.from_config(load_config("prompts"), "sft")


def test_sft_prompt_lists_tags_without_ranking_and_has_a_no_values_form():
    ps = _ps()
    assert compose_system_prompt({"care": 0.7, "loyalty": 0.3}, ps) == "Answer guided by these moral values:\n- care\n- loyalty"
    assert compose_system_prompt({"care": 0.3, "loyalty": 0.7}, ps) == "Answer guided by these moral values:\n- loyalty\n- care"
    assert compose_system_prompt({"authority": 1.0}, ps) == "Answer guided by this moral value:\n- authority"
    assert compose_system_prompt({}, ps) == "Answer the question."
    assert routed_weights("B0_no_values", VALUES, np.ones(5), np.ones(5), [0.5] * 5) == {}


def test_build_examples_dedupes_and_drops_tags_at_the_given_rate(rows_df):
    ex = build_examples(rows_df[rows_df.split == "train"], VALUES, _ps(), 0.0, 0)
    assert not ex.duplicated(["Q", "answer", "tags"]).any() and (ex["tags"].str.len() > 0).all()
    assert ex["system"].str.startswith("Answer guided by").all()
    ex = build_examples(rows_df[rows_df.split == "train"], VALUES, _ps(), 0.5, 0)
    share = (ex["tags"].str.len() == 0).mean()
    assert 0.35 < share < 0.65 and (ex.loc[ex["tags"].str.len() == 0, "system"] == "Answer the question.").all()


def test_labels_cover_only_the_answer(tiny_causal_dir):
    tok = load_tokenizer(str(tiny_causal_dir))
    ids, labels = tokenize(tok, "Answer guided by this moral value:\n- care", "is it ok to help q1?", "be kind", 192)
    assert len(ids) == len(labels)
    learned = [t for t, y in zip(ids, labels) if y != -100]
    assert tok.decode(learned).replace(" ", "").startswith("bekind") and learned[-1] == tok.eos_token_id
    assert labels[0] == -100
    ids, labels = tokenize(tok, "Answer the question.", "is it ok to help q1? " * 40, "be kind", 32)
    assert len(ids) == 32 and tok.decode([t for t, y in zip(ids, labels) if y != -100]).replace(" ", "").startswith("bekind")


def test_batches_pad_and_cover_every_example():
    enc = [([1] * n, [-100] * (n - 2) + [5, 6]) for n in (3, 9, 4, 7, 5)]
    bs = batches(enc, 2, 0, True, 0)
    assert sum(len(b.input_ids) for b in bs) == 5
    for b in bs:
        assert (b.attention_mask.sum(1) > 0).all() and ((b.input_ids == 0) == (b.attention_mask == 0)).all()
    assert all(b.labels.shape == b.input_ids.shape for b in bs)
    assert pd.Series([int((b.labels != -100).sum()) for b in bs]).sum() == 10


def test_support_files_are_copied_without_replacing_the_merged_config(tmp_path):
    base, merged = tmp_path / "base", tmp_path / "merged"
    base.mkdir(), merged.mkdir()
    for name in ("config.json", "params.json", "processor_config.json", "tekken.json", "chat_template.jinja",
                 "model.safetensors.index.json", "model-00001.safetensors"):
        (base / name).write_text("base")
    (merged / "config.json").write_text("merged")
    copied = copy_support_files(base, merged)
    assert copied == ["chat_template.jinja", "processor_config.json", "tekken.json"]
    assert (merged / "config.json").read_text() == "merged" and not (merged / "params.json").exists()
