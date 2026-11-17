"""Router baselines: prior (no learning) and TF-IDF + logistic regression on soft labels."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from cmva.training import soft_bce


def prior_probs(Y_train: np.ndarray, n: int) -> np.ndarray:
    """Training-set average soft label, the same for every question (the floor)."""
    return np.tile(Y_train.mean(0), (n, 1))


def fit_lr_soft(X, y_soft: np.ndarray, C: float) -> LogisticRegression:
    """Soft-label trick: each example appears twice — label 1 weighted s, label 0 weighted 1 − s.
    The weighted log-loss equals BCE on the soft label s."""
    Xd = sparse.vstack([X, X])
    yd = np.r_[np.ones(X.shape[0]), np.zeros(X.shape[0])]
    wd = np.r_[y_soft, 1 - y_soft]
    return LogisticRegression(C=C, max_iter=2000).fit(Xd, yd, sample_weight=wd)


@dataclass
class TfidfResult:
    P: np.ndarray
    C: float
    vectorizer: TfidfVectorizer
    models: list
    dev_losses: dict = field(default_factory=dict)

    def top_words(self, values: list[str], k: int = 10) -> dict[str, list[str]]:
        vocab = np.array(self.vectorizer.get_feature_names_out())
        return {v: vocab[np.argsort(-m.coef_[0])[:k]].tolist() for v, m in zip(values, self.models)}


def fit_tfidf_lr(texts: list[str], idx: dict[str, np.ndarray], Y_soft: np.ndarray, C_grid=(0.25, 1.0, 4.0),
                 ngram_range=(1, 2), min_df: int = 2, max_features: int = 100_000) -> TfidfResult:
    """Fit one LR per value for each C; keep the C with the lowest dev soft-BCE."""
    vec = TfidfVectorizer(ngram_range=tuple(ngram_range), min_df=min_df, max_features=max_features, sublinear_tf=True)
    X_tr = vec.fit_transform([texts[i] for i in idx["train"]])
    X_all = vec.transform(texts)
    best, losses = None, {}
    for C in C_grid:
        models = [fit_lr_soft(X_tr, Y_soft[idx["train"], j], C) for j in range(Y_soft.shape[1])]
        P = np.column_stack([m.predict_proba(X_all)[:, 1] for m in models])
        losses[C] = soft_bce(P[idx["dev"]], Y_soft[idx["dev"]])
        if best is None or losses[C] < best.dev_losses["best"]:
            best = TfidfResult(P, C, vec, models, {"best": losses[C]})
    best.dev_losses = losses
    return best
