"""Label tables.

QuestionTable (router, D-006): one row per question; soft label = mean of its rows' moral-vectors,
i.e. the share of RoTs/annotators that tagged each value.

PairTable (reward model, D-014): one row per (question, chatbot answer); for each value, the share
of that value's RoTs whose answer label is Agree. Values with no tagged RoT are masked (unknown).
Neutral (A_agrees = 1) rows are excluded.

RevisionTable (value-expression model, D-026): one row per (question, human revision); label = the values of
the RoT(s) that revision was written to follow.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


def gold_sets(Y_soft: np.ndarray, majority: float = 0.5) -> list[set[int]]:
    """Values most annotators agree on; if none reach the majority, the top-scoring value(s).
    The router always routes to >= 1 value, so the gold set always has >= 1 value."""
    out = []
    for row in Y_soft:
        s = set(np.where(row >= majority)[0].tolist())
        out.append(s if s else set(np.where(row == row.max())[0].tolist()))
    return out


def split_index(split_col: pd.Series, splits: list[str]) -> dict[str, np.ndarray]:
    return {s: np.where(split_col.values == s)[0] for s in splits}


@dataclass
class QuestionTable:
    qdf: pd.DataFrame          # Q, split, n_rows, one soft-label column per value
    Y_soft: np.ndarray         # (n_questions, n_values) in [0, 1]
    Y_hard: np.ndarray         # soft >= 0.5
    gold: list[set[int]]
    idx: dict[str, np.ndarray]


def build_question_table(df: pd.DataFrame, values: list[str], splits: list[str]) -> QuestionTable:
    g = df.groupby(["Q", "split"], sort=True)
    qdf = pd.DataFrame({
        "soft": g["mv"].apply(lambda s: np.mean(np.stack(s.values), axis=0)),
        "n_rows": g.size(),
    }).reset_index()
    Y_soft = np.stack(qdf["soft"].values).astype(np.float64)
    qdf = qdf.drop(columns="soft")
    qdf[values] = Y_soft
    return QuestionTable(qdf, Y_soft, (Y_soft >= 0.5).astype(int), gold_sets(Y_soft), split_index(qdf["split"], splits))


@dataclass
class PairTable:
    qa: pd.DataFrame           # Q, A, split, one label column per value (NaN = unlabeled)
    Y_soft: np.ndarray         # share of tagged RoTs saying "follows" (0 where unlabeled)
    mask: np.ndarray           # 1 = labeled
    idx: dict[str, np.ndarray]


def build_pair_table(df: pd.DataFrame, values: list[str], splits: list[str]) -> PairTable:
    lab = df[df["A_agrees"].isin([0, 2])].reset_index(drop=True)
    long = pd.DataFrame(np.stack(lab["mv"].values), columns=values)
    long["Q"], long["A"], long["split"] = lab["Q"].values, lab["A"].astype(str).values, lab["split"].values
    long["agree"] = (lab["A_agrees"].values == 2).astype(float)
    long = long.melt(id_vars=["Q", "A", "split", "agree"], value_vars=values, var_name="value", value_name="tagged")
    long = long[long["tagged"] == 1]
    qa = (long.groupby(["Q", "A", "split", "value"])["agree"].mean()
              .unstack("value").reindex(columns=values).reset_index())
    Y = qa[values].fillna(0).values.astype(np.float32)
    M = qa[values].notna().values.astype(np.float32)
    return PairTable(qa, Y, M, split_index(qa["split"], splits))


@dataclass
class RevisionTable:
    rv: pd.DataFrame           # Q, answer (the human revision), split, n_rows, one label column per value
    Y_soft: np.ndarray         # share of this revision's RoTs tagged with each value (almost always 0 or 1)
    Y_hard: np.ndarray         # soft >= 0.5
    idx: dict[str, np.ndarray]


def build_revision_table(df: pd.DataFrame, values: list[str], splits: list[str]) -> RevisionTable:
    d = df.assign(answer=df["worker_answer"].astype(str))
    d = d[d["answer"].str.strip() != ""]
    g = d.groupby(["Q", "answer", "split"], sort=True)
    rv = pd.DataFrame({"soft": g["mv"].apply(lambda s: np.mean(np.stack(s.values), axis=0)), "n_rows": g.size()}).reset_index()
    Y_soft = np.stack(rv["soft"].values).astype(np.float64)
    rv = rv.drop(columns="soft")
    rv[values] = Y_soft
    return RevisionTable(rv, Y_soft, (Y_soft >= 0.5).astype(int), split_index(rv["split"], splits))
