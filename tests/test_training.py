"""Encoder loading and the training loop on a tiny model (CPU)."""

import numpy as np
import torch
from conftest import VALUES
from transformers import AutoTokenizer, DebertaV2Model

from cmva.training import EncoderConfig, load_encoder, make_loader, train_encoder
from cmva.utils import get_runtime


def _half_precision_copy(tiny_model_dir, tmp_path):
    """Same tiny model, but stored in fp16 like microsoft/deberta-v3-base on the Hub."""
    DebertaV2Model.from_pretrained(tiny_model_dir).half().save_pretrained(tmp_path)
    AutoTokenizer.from_pretrained(tiny_model_dir).save_pretrained(tmp_path)
    return str(tmp_path)


def test_load_encoder_returns_fp32_for_an_fp16_checkpoint(tiny_model_dir, tmp_path):
    model = load_encoder(_half_precision_copy(tiny_model_dir, tmp_path), len(VALUES))
    assert {p.dtype for p in model.parameters()} == {torch.float32}
    assert model.config.num_labels == len(VALUES)


def test_training_on_an_fp16_checkpoint_stays_finite(tiny_model_dir, tmp_path):
    """Regression for D-022: fp16 weights + AdamW gave a NaN loss at step 2."""
    path = _half_precision_copy(tiny_model_dir, tmp_path)
    tok = AutoTokenizer.from_pretrained(path)
    texts = ["Is it okay to lie?"] * 16
    Y = np.random.default_rng(0).random((16, len(VALUES)))
    dl = make_loader(tok, texts, Y, None, 16, 4, shuffle=False)
    ec = EncoderConfig(model_name=path, epochs=2, batch_size=4, lr=1e-3)
    _, hist, _ = train_encoder(ec, len(VALUES), dl, dl, Y, None, get_runtime(), log=lambda _: None)
    assert np.isfinite(hist[["train_loss", "dev_loss"]].values).all()
