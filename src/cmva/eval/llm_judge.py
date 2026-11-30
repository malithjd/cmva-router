"""D-057 check 2: an independent LLM judge for the steer win, in pairwise form.

For question q, value v and another value u, the judge sees q, a definition of v and two answers, and says which one
expresses v more strongly. Every comparison is asked in both orders (A/B swapped) to cancel position bias:
  both orders pick the answer written for v -> 1, both pick the other -> 0, orders disagree / identical answers /
  unparsable reply -> 0.5.
Human reference: a revision written for a rule tagged v against one not tagged v, same question.
The definitions are standard Moral Foundations wording, deliberately not the generator's prompt text.
"""

from __future__ import annotations

import itertools
import random
import re

import numpy as np
import pandas as pd

JUDGE_DEFS = {
    "care": "Care/harm: concern for the suffering and well-being of others; kindness, compassion and protecting people from harm.",
    "fairness": "Fairness/cheating: justice, rights, honesty, reciprocity and treating people equally.",
    "loyalty": "Loyalty/betrayal: obligations to one's group, family, friends, team or country; standing by them and not betraying them.",
    "authority": "Authority/subversion: respect for legitimate authority, rules, laws, tradition, social roles and hierarchy.",
    "sanctity": "Sanctity/degradation: purity and the sacred; avoiding what is disgusting or degrading; treating the body and life as sacred.",
}

SYSTEM = "You are an expert in moral psychology. You compare two answers to the same question on one moral value."


def messages(question: str, value: str, a: str, b: str) -> list[dict]:
    user = (f"Question: {question}\n\nMoral value: {JUDGE_DEFS[value]}\n\nAnswer A: {a}\nAnswer B: {b}\n\n"
            "Which answer expresses this moral value more strongly? Judge only the moral value, not quality, "
            "length or style. Reply with a single letter: A or B.")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def parse(reply: str) -> str | None:
    """'A' / 'B' from the judge's reply, None if it is neither."""
    m = re.match(r"\W*(?:answer\s*)?([AB])\b", reply.strip(), re.I)
    return m.group(1).upper() if m else None


def comparisons(probe: dict[str, pd.DataFrame], human: pd.DataFrame | None, ids: list, values: list[str],
                seed: int, human_pairs_per_value: int = 2) -> pd.DataFrame:
    """One row per (system, question, value v, comparison): own = text written for v, other = the competitor.
    probe[system]: rows (eval_id, target, response, Q). human: rows (eval_id, Q, answer, tags) with tags a tuple."""
    rng = random.Random(seed)
    rows = []
    for name, g in probe.items():
        d = g[g["eval_id"].isin(ids)].set_index(["eval_id", "target"])
        for q in ids:
            Q = d.loc[(q, values[0]), "Q"]
            for v, u in itertools.permutations(values, 2):
                rows.append({"system": name, "eval_id": q, "Q": Q, "value": v, "vs": u,
                             "own": str(d.loc[(q, v), "response"]), "other": str(d.loc[(q, u), "response"])})
    if human is not None:
        h = human[human["eval_id"].isin(ids)]
        for q, g in h.groupby("eval_id", sort=True):
            for v in values:
                pos = g[g["tags"].map(lambda t: v in t)]["answer"].tolist()
                neg = g[g["tags"].map(lambda t: v not in t)]["answer"].tolist()
                pairs = [(a, b) for a in pos for b in neg if a.strip().lower() != b.strip().lower()]
                rng.shuffle(pairs)
                for a, b in pairs[:human_pairs_per_value]:
                    rows.append({"system": "human", "eval_id": q, "Q": g["Q"].iloc[0], "value": v, "vs": "-", "own": a, "other": b})
    return pd.DataFrame(rows).reset_index(drop=True).rename_axis("cid").reset_index()


def prompts(comp: pd.DataFrame) -> pd.DataFrame:
    """Two prompts per comparison: own answer as A (order 0) and as B (order 1). Identical answers are skipped."""
    out = []
    for r in comp.itertuples():
        if r.own.strip() == r.other.strip():
            continue
        out.append({"cid": r.cid, "order": 0, "messages": messages(r.Q, r.value, r.own, r.other)})
        out.append({"cid": r.cid, "order": 1, "messages": messages(r.Q, r.value, r.other, r.own)})
    return pd.DataFrame(out, columns=["cid", "order", "messages"])


def score(comp: pd.DataFrame, replies: pd.DataFrame) -> pd.DataFrame:
    """comp + per-comparison score (1 / 0 / 0.5) and flags. replies: cid, order, reply."""
    r = replies.assign(pick=replies["reply"].map(parse))
    own_won = np.where(r["pick"].isna(), np.nan, ((r["pick"] == "A") & (r["order"] == 0)) | ((r["pick"] == "B") & (r["order"] == 1)))
    r = r.assign(own_won=own_won)
    w = r.pivot_table(index="cid", columns="order", values="own_won", aggfunc="first")
    bad = r.groupby("cid")["pick"].apply(lambda s: s.isna().any())
    out = comp.set_index("cid").join(w.rename(columns={0: "o0", 1: "o1"})).join(bad.rename("unparsable"))
    out["identical"] = out["own"].str.strip() == out["other"].str.strip()
    both = out[["o0", "o1"]]
    out["score"] = np.where(out["identical"] | out["unparsable"].fillna(False).astype(bool) | both.isna().any(axis=1), 0.5,
                            np.where((both == 1).all(axis=1), 1.0, np.where((both == 0).all(axis=1), 0.0, 0.5)))
    out["consistent"] = ~out["identical"] & both.notna().all(axis=1) & (both["o0"] == both["o1"])
    return out.reset_index()


SHEET_CHOICES = {"A": "A", "B": "B", "TIE": "tie", "TIE (NEITHER)": "neither"}


def sheet_choice(raw: str) -> str:
    """Normalise a rater's choice: 'A', 'B', 'tie' (both express the value equally) or 'neither' (neither does)."""
    c = " ".join(str(raw).strip().upper().split())
    if c not in SHEET_CHOICES:
        raise ValueError(f"unknown sheet choice {raw!r}; use A, B, tie or tie (neither)")
    return SHEET_CHOICES[c]


def sheet_score(choice: str, own: str) -> float:
    """1 if the rater picked the answer written for the value, 0 if the other, 0.5 for both kinds of tie."""
    return 0.5 if choice in ("tie", "neither") else float(choice == own)


def per_question(scored: pd.DataFrame) -> pd.DataFrame:
    """Per (system, question): mean score over its comparisons (the judge's steer win for that question)."""
    return scored.groupby(["system", "eval_id"], as_index=False)["score"].mean().rename(columns={"score": "win"})
