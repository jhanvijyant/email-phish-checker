from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

MODEL_PATH = Path("models/email_model.joblib")
MAX_CHARS = 5000  # long emails ko cut karke training fast rakhte hain


def build_pipeline():
    return make_pipeline(
        TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            max_features=100_000,
            sublinear_tf=True,
            lowercase=True,
        ),
        LogisticRegression(class_weight="balanced", max_iter=1000, C=4.0),
    )


def _clip(texts):
    return [t[:MAX_CHARS] for t in texts]


def fit(texts, labels):
    pipe = build_pipeline()
    pipe.fit(_clip(list(texts)), list(labels))
    return pipe


def save(pipe, path=MODEL_PATH):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, path)
    return path


def load(path=MODEL_PATH):
    return joblib.load(path)


def predict_proba(pipe, texts):
    """Return probability of phishing/spam (label 1) for each text."""
    return pipe.predict_proba(_clip(list(texts)))[:, 1]
