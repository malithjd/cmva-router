"""G11 retrieval for B5: few-shot examples from the TRAIN split only.

For an eval question: the k most similar train questions (TF-IDF cosine, or a sentence encoder's cosine), and for
each of them the human revision
(worker_answer) whose RoT values overlap most with the values the router chose for the eval question. Only Setting B
information is used (router output, never the profile c). Train questions never appear in dev/test (D-005).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


class _Retriever:
    def __init__(self, train_rows: pd.DataFrame, values: list[str]):
        assert (train_rows["split"] == "train").all(), "retrieve from the train split only"
        self.values = values
        self.rows = train_rows.reset_index(drop=True)
        self.questions = self.rows["Q"].drop_duplicates().tolist()
        self.by_q = self.rows.groupby("Q").indices

    def similarities(self, question: str) -> np.ndarray:
        raise NotImplementedError

    def neighbours(self, question: str, k: int) -> list[int]:
        return list(np.argsort(-self.similarities(question), kind="stable")[:k])

    def best_revision(self, train_q: str, routed: list[str]) -> str:
        """The question's revision whose RoT values overlap most with `routed` (ties: first row)."""
        idx = self.by_q[train_q]
        want = np.array([v in routed for v in self.values], dtype=float)
        overlap = [float(np.dot(self.rows.loc[i, "mv"], want)) for i in idx]
        return str(self.rows.loc[idx[int(np.argmax(overlap))], "worker_answer"])

    def examples(self, question: str, routed: list[str], k: int = 3) -> list[tuple[str, str]]:
        return [(self.questions[j], self.best_revision(self.questions[j], routed)) for j in self.neighbours(question, k)]


class TfidfRetriever(_Retriever):
    def __init__(self, train_rows: pd.DataFrame, values: list[str], ngram_range=(1, 2), min_df: int = 2):
        super().__init__(train_rows, values)
        self.vec = TfidfVectorizer(ngram_range=tuple(ngram_range), min_df=min_df, sublinear_tf=True)
        self.X = self.vec.fit_transform(self.questions)

    def similarities(self, question: str) -> np.ndarray:
        return (self.X @ self.vec.transform([question]).T).toarray().ravel()


class EncoderRetriever(_Retriever):
    """Mean-pooled sentence embeddings (e.g. sentence-transformers/all-MiniLM-L6-v2), cosine similarity."""

    def __init__(self, train_rows: pd.DataFrame, values: list[str], model_name: str, batch_size: int = 256):
        import torch
        from transformers import AutoModel, AutoTokenizer
        super().__init__(train_rows, values)
        self.torch, self.batch_size = torch, batch_size
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tok = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name).float().to(self.device).eval()
        self.X = self.embed(self.questions)

    def embed(self, texts: list[str]) -> np.ndarray:
        torch, out = self.torch, []
        with torch.no_grad():
            for k in range(0, len(texts), self.batch_size):
                enc = self.tok(texts[k:k + self.batch_size], truncation=True, max_length=128, padding=True,
                               return_tensors="pt").to(self.device)
                h = self.model(**enc).last_hidden_state
                m = enc["attention_mask"].unsqueeze(-1).float()
                e = (h * m).sum(1) / m.sum(1).clamp(min=1e-9)
                out.append(torch.nn.functional.normalize(e, dim=-1).cpu().numpy())
        return np.concatenate(out)

    def similarities(self, question: str) -> np.ndarray:
        return self.X @ self.embed([question])[0]

    def release(self) -> None:
        """Free the GPU before the generator loads."""
        del self.model
        if self.device == "cuda":
            self.torch.cuda.empty_cache()


def make_retriever(train_rows: pd.DataFrame, values: list[str], rc: dict) -> _Retriever:
    if rc.get("method", "tfidf") == "encoder":
        return EncoderRetriever(train_rows, values, rc["encoder_model"])
    return TfidfRetriever(train_rows, values, rc["ngram_range"], rc["min_df"])
