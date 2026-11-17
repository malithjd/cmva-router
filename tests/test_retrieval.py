import numpy as np
import pandas as pd
import pytest
from conftest import VALUES

from cmva.generation.retrieval import TfidfRetriever


def _train():
    rows = []
    for q, revs in {"is it ok to cheat on a test at school": [([0, 1, 0, 0, 0], "Cheating is unfair."), ([1, 0, 0, 0, 0], "It hurts you.")],
                    "should i lie to my best friend": [([0, 0, 1, 0, 0], "Stay loyal and honest."), ([0, 1, 0, 0, 0], "Lying is unfair.")],
                    "what is your favourite food": [([1, 0, 0, 0, 0], "Pizza.")]}.items():
        for mv, a in revs:
            rows.append({"Q": q, "worker_answer": a, "mv": np.array(mv, float), "split": "train"})
    return pd.DataFrame(rows)


def test_neighbours_and_value_aware_revision():
    r = TfidfRetriever(_train(), VALUES, min_df=1)
    ex = r.examples("is it ok to cheat on a school test", ["fairness"], k=2)
    assert ex[0] == ("is it ok to cheat on a test at school", "Cheating is unfair.")
    assert r.examples("is it ok to cheat on a school test", ["care"], k=1)[0][1] == "It hurts you."
    assert r.examples("should i lie to my best friend", ["loyalty"], k=1)[0][1] == "Stay loyal and honest."


def test_encoder_retriever_ranks_paraphrases_first(tiny_model_dir):
    from cmva.generation.retrieval import EncoderRetriever, make_retriever
    r = EncoderRetriever(_train(), VALUES, str(tiny_model_dir))
    assert r.X.shape[0] == 3 and np.allclose(np.linalg.norm(r.X, axis=1), 1, atol=1e-5)
    assert r.neighbours("what is your favourite food", 1) == [r.questions.index("what is your favourite food")]
    r.release()
    rc = {"method": "tfidf", "ngram_range": [1, 2], "min_df": 1}
    assert isinstance(make_retriever(_train(), VALUES, rc), TfidfRetriever)


def test_train_only():
    bad = _train().assign(split=["train"] * 4 + ["test"])
    with pytest.raises(AssertionError, match="train split only"):
        TfidfRetriever(bad, VALUES, min_df=1)
