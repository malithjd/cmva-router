"""G11 retrieval for B5: few-shot examples from the TRAIN split only.

For an eval question: the k most similar train questions (TF-IDF cosine), and for each of them the human revision
(worker_answer) whose RoT values overlap most with the values the router chose for the eval question. Only Setting B
information is used (router output, never the profile c). Train questions never appear in dev/test (D-005).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


class TfidfRetriever:
    def __init__(self, train_rows: pd.DataFrame, values: list[str], ngram_range=(1, 2), min_df: int = 2):
        assert (train_rows["split"] == "train").all(), "retrieve from the train split only"
        self.values = values
        self.rows = train_rows.reset_index(drop=True)
        self.questions = self.rows["Q"].drop_duplicates().tolist()
        self.by_q = self.rows.groupby("Q").indices
        self.vec = TfidfVectorizer(ngram_range=tuple(ngram_range), min_df=min_df, sublinear_tf=True)
        self.X = self.vec.fit_transform(self.questions)

    def neighbours(self, question: str, k: int) -> list[int]:
        sims = (self.X @ self.vec.transform([question]).T).toarray().ravel()
        return list(np.argsort(-sims, kind="stable")[:k])

    def best_revision(self, train_q: str, routed: list[str]) -> str:
        """The question's revision whose RoT values overlap most with `routed` (ties: first row)."""
        idx = self.by_q[train_q]
        want = np.array([v in routed for v in self.values], dtype=float)
        overlap = [float(np.dot(self.rows.loc[i, "mv"], want)) for i in idx]
        return str(self.rows.loc[idx[int(np.argmax(overlap))], "worker_answer"])

    def examples(self, question: str, routed: list[str], k: int = 3) -> list[tuple[str, str]]:
        return [(self.questions[j], self.best_revision(self.questions[j], routed)) for j in self.neighbours(question, k)]
