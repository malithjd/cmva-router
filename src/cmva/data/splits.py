"""Question-level leak handling (see docs/DECISIONS.md D-005).

MIC's official split is grouped by (question, answer) pair, so the same question can sit in train
and test with a different chatbot answer. Anything that reads only the question would then be
tested on questions it trained on. Fix: a question keeps its earliest split; later copies are dropped.
"""

from __future__ import annotations

import pandas as pd

DEFAULT_ORDER = ("train", "dev", "test")


def count_question_leaks(df: pd.DataFrame) -> int:
    """Number of questions that appear in more than one split."""
    return int((df.groupby("Q")["split"].nunique() > 1).sum())


def remove_question_leaks(df: pd.DataFrame, order=DEFAULT_ORDER) -> tuple[pd.DataFrame, dict[str, int]]:
    """Drop dev/test rows whose question already appears in an earlier split. Idempotent."""
    seen: set[str] = set()
    dropped: dict[str, int] = {}
    for split in order:
        if split != order[0]:
            leak = (df["split"] == split) & df["Q"].isin(seen)
            dropped[split] = int(leak.sum())
            df = df[~leak]
        seen |= set(df.loc[df["split"] == split, "Q"])
    return df.reset_index(drop=True), dropped
