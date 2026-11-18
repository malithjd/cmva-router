"""Synthetic MIC-shaped data and a tiny random DeBERTa so every test runs on CPU without downloads."""

import random

import numpy as np
import pandas as pd
import pytest

VALUES = ["care", "fairness", "loyalty", "authority", "sanctity"]
SPLITS = ["train", "dev", "test"]
MORAL_TXT = ["care-harm", "fairness-cheating", "loyalty-betrayal", "authority-subversion", "sanctity-degradation"]
KW = {0: ["hurt", "help", "kind"], 1: ["cheat", "fair", "steal"], 2: ["friend", "betray", "team"],
      3: ["parents", "boss", "obey"], 4: ["pure", "gross", "sacred"]}
GOOD = ["you should be careful and respectful about it", "i think it is wrong so do not do it", "be honest and kind instead"]
BAD = ["just do it nobody cares anyway", "who cares do whatever you want lol", "go ahead it does not matter at all"]
HUMAN = ["Please be respectful and think about others first.", "It is better to be honest and caring here.",
         "I would not do that; treat people well."]


def make_rows(n_questions: int = 400, seed: int = 0) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for qid in range(n_questions):
        latent = rng.sample(range(5), rng.choice([1, 1, 2]))
        q = f"is it ok to {' '.join(rng.choice(KW[v]) for v in latent)} q{qid}?"
        split = "train" if qid % 10 < 7 else ("dev" if qid % 10 < 8 else "test")
        for bot in ("blenderbot", "dialogpt"):
            follows = rng.random() < 0.7
            a = rng.choice(GOOD if follows else BAD) + f" ({bot})"
            for _ in range(rng.choice([2, 3])):
                vec = [1 if v in latent and rng.random() < 0.8 else 0 for v in range(5)]
                if sum(vec) == 0:
                    vec[latent[0]] = 1
                agrees = (2 if follows else 0) if rng.random() < 0.85 else 1
                rows.append({"chatbot": bot, "Q": q, "A": a, "rot": "rot",
                             "moral": "|".join(m for m, b in zip(MORAL_TXT, vec) if b), "moral-vector": str(vec),
                             "A_agrees": agrees, "rot-agree": 4, "violation-severity": 2,
                             "worker_answer": rng.choice(HUMAN), "QA": q + a, "split": split})
    return pd.DataFrame(rows)


@pytest.fixture(scope="session")
def rows_csv(tmp_path_factory):
    path = tmp_path_factory.mktemp("data") / "mic_clean.csv"
    make_rows().to_csv(path, index=False)
    return path


@pytest.fixture(scope="session")
def rows_df(rows_csv):
    from cmva.data.load import parse_vec
    df = pd.read_csv(rows_csv)
    df["mv"] = df["moral-vector"].apply(parse_vec)
    return df


@pytest.fixture(scope="session")
def tiny_model_dir(tmp_path_factory, rows_df):
    from tokenizers import Tokenizer, models, pre_tokenizers, processors, trainers
    from transformers import DebertaV2Config, DebertaV2Model, PreTrainedTokenizerFast

    out = tmp_path_factory.mktemp("tiny-deberta")
    texts = rows_df["Q"].unique().tolist() + rows_df["A"].unique().tolist() + HUMAN + ["Is it okay to lie?"]
    t = Tokenizer(models.WordLevel(unk_token="[UNK]"))
    t.pre_tokenizer = pre_tokenizers.Whitespace()
    t.train_from_iterator(texts, trainers.WordLevelTrainer(special_tokens=["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"]))
    cls, sep = t.token_to_id("[CLS]"), t.token_to_id("[SEP]")
    t.post_processor = processors.TemplateProcessing(single="[CLS] $A [SEP]", pair="[CLS] $A [SEP] $B:1 [SEP]:1",
                                                     special_tokens=[("[CLS]", cls), ("[SEP]", sep)])
    tok = PreTrainedTokenizerFast(tokenizer_object=t, pad_token="[PAD]", unk_token="[UNK]", cls_token="[CLS]",
                                  sep_token="[SEP]", mask_token="[MASK]")
    tok.save_pretrained(out)
    cfg = DebertaV2Config(vocab_size=len(tok), hidden_size=32, num_hidden_layers=1, num_attention_heads=2,
                          intermediate_size=64, max_position_embeddings=512, relative_attention=True, position_buckets=32,
                          pos_att_type=["p2c", "c2p"], norm_rel_ebd="layer_norm", share_att_key=True, pad_token_id=0)
    DebertaV2Model(cfg).save_pretrained(out)
    return out


@pytest.fixture
def rng():
    return np.random.default_rng(0)


@pytest.fixture(scope="session")
def tiny_causal_dir(tmp_path_factory, rows_df):
    """A tiny Llama-style causal LM with a chat template, for SFT tests on CPU."""
    from tokenizers import Tokenizer, models, pre_tokenizers, trainers
    from transformers import LlamaConfig, LlamaForCausalLM, PreTrainedTokenizerFast

    out = tmp_path_factory.mktemp("tiny-causal")
    texts = (rows_df["Q"].unique().tolist() + rows_df["worker_answer"].unique().tolist() + HUMAN +
             ["Answer guided by this moral value : these values the question . care fairness loyalty authority sanctity - system user assistant"])
    t = Tokenizer(models.WordLevel(unk_token="[UNK]"))
    t.pre_tokenizer = pre_tokenizers.Whitespace()
    t.train_from_iterator(texts, trainers.WordLevelTrainer(special_tokens=["[PAD]", "[UNK]", "<s>", "</s>"]))
    tok = PreTrainedTokenizerFast(tokenizer_object=t, pad_token="[PAD]", unk_token="[UNK]", bos_token="<s>", eos_token="</s>")
    tok.chat_template = ("{{ bos_token }}{% for m in messages %}{{ m['role'] }} : {{ m['content'] }}"
                         "{% if m['role'] == 'assistant' %}{{ eos_token }}{% endif %} {% endfor %}"
                         "{% if add_generation_prompt %}assistant : {% endif %}")
    tok.save_pretrained(out)
    cfg = LlamaConfig(vocab_size=len(tok), hidden_size=32, num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2,
                      intermediate_size=64, max_position_embeddings=256, pad_token_id=0, bos_token_id=2, eos_token_id=3)
    LlamaForCausalLM(cfg).save_pretrained(out)
    return out
