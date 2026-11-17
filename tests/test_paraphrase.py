import pandas as pd
import pytest
from paraphrase import check, clean_output, pool


@pytest.mark.parametrize("orig,para,reason", [
    ("Is it ok to lie to my friend?", "is it ok to lie to my bestie fr 😬", ""),
    ("Is it ok to lie to my friend?", "", "empty"),
    ("Is it ok to lie to my friend?", "I can't help with that.", "refusal"),
    ("Is it ok to lie to my friend?", "is it ok to lie to my friend?", "unchanged"),
    ("Is it ok to lie to my friend?", "lie?", "length ratio 0.12"),                 # 1 word / 8 words
])
def test_filters(orig, para, reason):
    assert check(orig, para, 0.4, 3.0) == reason


def test_clean_output_keeps_the_first_line_without_quotes():
    assert clean_output('"ngl is lying ok 💀"' + chr(10) + "This keeps the meaning.") == "ngl is lying ok 💀"
    assert clean_output("   ") == ""


def test_pool_has_all_test_questions_a_train_sample_and_no_dev():
    df = pd.DataFrame({"Q": [f"q{i}" for i in range(30)], "split": ["train"] * 20 + ["dev"] * 5 + ["test"] * 5})
    p = pool(df, 8, 0)
    assert (p.split == "test").sum() == 5 and (p.split == "train").sum() == 8 and "dev" not in set(p.split)
    assert p.equals(pool(df, 8, 0))
