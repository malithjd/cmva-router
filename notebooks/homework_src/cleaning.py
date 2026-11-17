"""Stage 1: filtering and basic cleaning of the data"""

import html
import unicodedata
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent.parent
RAW_PATH = ROOT / 'data' / 'raw' / 'MIC.csv'
CLEAN_PATH = ROOT / 'data' / 'processed' / '01_cleaned.parquet'

VALID_CHATBOTS = ['blenderbot', 'gpt-neo', 'dialoGPT']

FOUNDATIONS = ['care', 'fairness', 'loyalty', 'authority', 'sanctity']
RE_MORAL = r'^(?:care|fairness|loyalty|authority|sanctity|liberty)(?:\s*\|\s*(?:care|fairness|loyalty|authority|sanctity|liberty))*$'
RE_ROT_NUMBER = r'^\s*\d+\s*$' #some rot had only numbers instead of texts

RE_INVISIBLE  = re.compile(r"[\u200b-\u200f\u00ad\u2028\u2029\ufeff]") #To get charactors we cant see but tokenizer can (\u200b, \u00ad)
RE_CONTROL    = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]") #old "machine" characters (bell, backspace….)
RE_URL        = re.compile(r"https?://\S+|www\.\S+")
RE_ELONGATION = re.compile(r"([A-HJ-Za-hj-z])\1{2,}")       #Only matches letters except i/I, not repeated numbers or punctuation. (Ex: WWIII stays same, Henry VIII stays same, but "heyyyy" becomes "hey", NOOOOO becomes NOO, "!!!" stays same)
RE_WHITESPACE = re.compile(r"\s+") #To trim inter-word multispaces later


def preprocess_for_project(text: str) -> str:
    """
    Cleaning + normalization for the CMVA / MIC fields (Q, A, rot).
    Rule: reduce noise, NOT information.
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    # 1) Unescape HTML twice: "&amp;amp;" -> "&amp;" -> "&"
    text = html.unescape(html.unescape(text))

    # 2) Unicode NFKC normalization
    text = unicodedata.normalize("NFKC", text)
    QUOTE_MAP = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})

    # 3) Remove invisible characters; turn control characters into spaces
    text = RE_INVISIBLE.sub("", text)
    text = RE_CONTROL.sub(" ", text)

    # 4) URLs -> placeholder
    text = RE_URL.sub(" [URL] ", text)

    # 5) Cap letter elongation at 2: "sooooo" -> "soo"
    text = RE_ELONGATION.sub(r"\1\1", text)

    # 6) Collapse whitespace LAST
    return RE_WHITESPACE.sub(" ", text).strip()


def filter_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Drop broken rows, blank/invalid moral labels, number-only rots,
    remove 'liberty' from labels, then drop duplicates."""
    # Keep only the 3 real chatbots (drops 11 broken CSV rows)
    df_v1 = df[df['chatbot'].isin(VALID_CHATBOTS)]

    # Keep only valid moral labels (drops 5,625 blank labels)
    df_v2 = df_v1[df_v1['moral'].str.contains(RE_MORAL, regex=True, na=False)]

    # Drop rows where rot is just a number
    df_v3 = df_v2[~df_v2['rot'].str.contains(RE_ROT_NUMBER, regex=True, na=False)]

    # Remove 'liberty' from labels (not in the paper); drop rows left with no label
    df_v4 = df_v3.assign(
        moral=df_v3['moral'].map(
            lambda m: '|'.join(f.strip() for f in m.split('|') if f.strip() != 'liberty')
        )
    )
    df_v4 = df_v4[df_v4['moral'] != '']

    # Drop duplicates LAST, so it also catches twins created by the liberty step
    df_v5 = df_v4.drop_duplicates(subset=['Q', 'A', 'chatbot', 'rot', 'moral'], keep='first')

    # Drop rows with no official MIC split (train/dev/test)
    df_v6 = df_v5[df_v5['split'].isin(['train', 'dev', 'test'])]

    print(len(df), '->', len(df_v1), '->', len(df_v2), '->', len(df_v3), '->', len(df_v4), '->', len(df_v5), '->', len(df_v6))
    return df_v6

def add_moral_vector(df: pd.DataFrame) -> pd.DataFrame:
    """Replace MIC's 6-slot moral-vector (includes liberty) with a
    5-slot one rebuilt from the cleaned 'moral' column."""
    df = df.drop(columns=['moral-vector'])
    df['moral_vec5'] = df['moral'].map(
        lambda m: [1.0 if f in m.split('|') else 0.0 for f in FOUNDATIONS]
    )
    return df

TEXT_COLS = ['Q', 'A', 'rot']

def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add Q_CLEAN, A_CLEAN, rot_CLEAN next to the original columns."""
    df = df.copy()
    for col in TEXT_COLS:
        df[f'{col}_CLEAN'] = df[col].map(preprocess_for_project)
    return df

# Build and Save

def build(raw_path: Path = RAW_PATH, out_path: Path = CLEAN_PATH) -> pd.DataFrame:
    """Run the full cleaning stage from the raw CSV and save the result."""
    df = pd.read_csv(raw_path)
    df = filter_rows(df)
    df = add_moral_vector(df)
    df = clean_text_columns(df)
    df = df.reset_index(names='raw_row')

    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out_path, index=False)
    print(f'Saved {len(df):,} rows -> {out_path}')
    return df


def load(rebuild: bool = False) -> pd.DataFrame:
    """Load the cleaned data; build it first if the file is missing."""
    if CLEAN_PATH.exists() and not rebuild:
        return pd.read_parquet(CLEAN_PATH)
    return build()


if __name__ == '__main__':
    build()