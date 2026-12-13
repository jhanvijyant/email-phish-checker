"""Load the email corpora into a common schema: source, text, label.

Label 1 = phishing or spam, label 0 = legitimate.
Each source file is loaded separately so we can evaluate across sources.
"""
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/email")

# Sources that contain both classes. Used for leave-one-source-out evaluation.
MIXED_SOURCES = ["Enron", "Ling", "CEAS_08", "SpamAssasin"]
# Sources with only phishing/spam examples. Used as extra positive-only test sets.
POSITIVE_ONLY_SOURCES = ["Nazario", "Nigerian_Fraud"]


def _read(path: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(path, low_memory=False, encoding="utf-8", on_bad_lines="skip")
    except UnicodeDecodeError:
        return pd.read_csv(path, low_memory=False, encoding="latin-1", on_bad_lines="skip")


def load_source(name: str, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Return a cleaned DataFrame with columns: source, text, label."""
    df = _read(Path(data_dir) / f"{name}.csv")
    subject = df["subject"].fillna("") if "subject" in df.columns else ""
    body = df["body"].fillna("").astype(str)
    text = (subject.astype(str) + " " + body).str.strip()

    out = pd.DataFrame({"source": name, "text": text, "label": df["label"].astype(int)})
    out = out[out["text"].str.len() > 0]
    out = out.drop_duplicates(subset=["text"])
    return out.reset_index(drop=True)


def load_all(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Load every named source into a dict keyed by source name."""
    names = MIXED_SOURCES + POSITIVE_ONLY_SOURCES
    return {n: load_source(n, data_dir) for n in names}
