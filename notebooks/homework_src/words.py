"""Stage 2: word-level tokenization (NLTK, lowercased) for n-gram and TF-IDF models."""

import nltk
import pandas as pd

from src.cleaning import ROOT, TEXT_COLS, load as load_clean

WORDS_PATH = ROOT / 'data' / 'processed' / '02_words.parquet'


def _ensure_nltk_data():
    """Download NLTK's sentence splitter the first time only."""
    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        nltk.download('punkt_tab', quiet=True)


def tokenize_text(text: str) -> list[list[str]]:
    """One text -> list of sentences; each sentence is a list of lowercase tokens."""
    if not isinstance(text, str) or not text.strip():
        return []
    return [
        [tok.lower() for tok in nltk.word_tokenize(sent)]
        for sent in nltk.sent_tokenize(text)
    ]

def tokenize_text(text: str) -> list[list[str]]:
    """One text -> list of sentences; each sentence is a list of lowercase tokens."""
    if not isinstance(text, str) or not text.strip():
        return []
    text = text.replace('[URL]', 'URLTOKEN')
    return [
        ['<url>' if tok == 'URLTOKEN' else tok.lower() for tok in nltk.word_tokenize(sent)]
        for sent in nltk.sent_tokenize(text)
    ]

def tokenize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add Q_WORDS, A_WORDS, rot_WORDS (lists of sentences) from the _CLEAN columns."""
    df = df.copy()
    for col in TEXT_COLS:
        print(f'Tokenizing {col}...')
        df[f'{col}_WORDS'] = df[f'{col}_CLEAN'].map(tokenize_text)
    return df

def build(out_path=WORDS_PATH) -> pd.DataFrame:
    """Load stage 1, tokenize Q / A / rot, and save stage 2."""
    _ensure_nltk_data()
    df = load_clean()
    df = tokenize_columns(df)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out_path, index=False)
    print(f'Saved {len(df):,} rows -> {out_path}')
    return df


def _to_lists(sentences) -> list[list[str]]:
    """Parquet gives back NumPy arrays; turn them into plain Python lists."""
    return [list(sent) for sent in sentences]


def load(rebuild: bool = False) -> pd.DataFrame:
    """Load tokenized data; build it first if the file is missing."""
    if WORDS_PATH.exists() and not rebuild:
        df = pd.read_parquet(WORDS_PATH)
        for col in TEXT_COLS:
            df[f'{col}_WORDS'] = df[f'{col}_WORDS'].map(_to_lists)
        return df
    return build()


if __name__ == '__main__':
    build()