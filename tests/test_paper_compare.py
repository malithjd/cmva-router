import numpy as np
import pandas as pd
from paper_compare import PAPER, mean_ci, rouge_items, verdict


def test_rouge_items_and_ci():
    r = rouge_items(["i would tell the truth"], ["i would tell the truth"])
    assert r.loc[0, "rougeL"] == 1.0
    m, lo, hi = mean_ci(np.array([0.1, 0.2, 0.3, 0.4]), 200, 0)
    assert lo <= m <= hi and m == 0.25


def test_verdict_applies_every_rule():
    n = 200
    rng = np.random.default_rng(0)
    items = pd.DataFrame({"eval_id": [f"d{i}" for i in range(n)], "config": "B4", "rougeL": 0.25 + rng.normal(0, 0.05, n),
                          "refusal": False, "vmatch_profile": 0.3})
    echo = pd.DataFrame({"eval_id": items["eval_id"], "rougeL": 0.14})
    good = {"system": "B4", **{t: 0.3 for t in PAPER}, **{f"{t}_low": 0.28 for t in PAPER}}
    v = verdict(pd.DataFrame([good]), "B4", items, echo, None, 200, 0)
    assert v["ALL PASS"]
    weak = {**good, "rougeL": 0.19, "rouge2_low": 0.05}
    v = verdict(pd.DataFrame([weak]), "B4", items, echo, None, 200, 0)
    assert not v["ALL PASS"] and not v["ROUGE-L >= 0.20"]
    prompt = items.assign(vmatch_profile=0.5)
    v = verdict(pd.DataFrame([good]), "B4", items, echo, prompt, 200, 0)
    assert not v["ALL PASS"]                                  # value match fell below the prompt-based system
    human = pd.Series(0.33, index=items["eval_id"])
    v = verdict(pd.DataFrame([good]), "B4", items, echo, prompt, 200, 0, human)
    assert not v["ALL PASS"] and v["ALL PASS with fallback guard"]     # 0.30 is within 0.05 of 0.33
    v = verdict(pd.DataFrame([good]), "B4", items, echo, prompt, 200, 0, human.add(0.1))
    assert not v["ALL PASS with fallback guard"]
