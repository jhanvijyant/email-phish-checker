"""Leave-one-source-out evaluation, then train the final model on all sources.

Run: python train.py
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from email_checker.data import MIXED_SOURCES, POSITIVE_ONLY_SOURCES, load_all
from email_checker.model import fit, predict_proba, save

THRESHOLD = 0.5
RESULTS_PATH = Path("models/cross_source_results.json")


def metrics(y_true, y_pred):
    p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "precision": round(float(p), 4),
        "recall": round(float(r), 4),
        "f1": round(float(f), 4),
        "false_positive_rate": round(float(fp / (fp + tn)) if (fp + tn) else 0.0, 4),
        "n_test": int(len(y_true)),
    }


def leave_one_source_out(sources):
    results = {}
    for held_out in MIXED_SOURCES:
        train_df = pd.concat([sources[s] for s in MIXED_SOURCES if s != held_out], ignore_index=True)
        test_df = sources[held_out]

        pipe = fit(train_df["text"], train_df["label"])
        probs = predict_proba(pipe, test_df["text"])
        preds = (probs >= THRESHOLD).astype(int)
        results[held_out] = metrics(test_df["label"].values, preds)
        print(f"[held out: {held_out}] {results[held_out]}")
    return results


def positive_only_recall(sources):
    """Positive-only sources: model trained on all mixed sources, measure detection rate."""
    train_df = pd.concat([sources[s] for s in MIXED_SOURCES], ignore_index=True)
    pipe = fit(train_df["text"], train_df["label"])

    results = {}
    for name in POSITIVE_ONLY_SOURCES:
        df = sources[name]
        probs = predict_proba(pipe, df["text"])
        detected = int((probs >= THRESHOLD).sum())
        results[name] = {
            "detection_rate": round(detected / len(df), 4),
            "detected": detected,
            "n_test": int(len(df)),
        }
        print(f"[positive-only: {name}] {results[name]}")
    return results


def train_final(sources):
    all_df = pd.concat(
        [sources[s] for s in MIXED_SOURCES + POSITIVE_ONLY_SOURCES], ignore_index=True
    )
    pipe = fit(all_df["text"], all_df["label"])
    path = save(pipe)
    print(f"Saved final model to {path} (trained on {len(all_df)} rows)")


def main():
    sources = load_all()
    for name, df in sources.items():
        print(f"{name}: {len(df)} rows, label counts {df['label'].value_counts().to_dict()}")

    print("\n--- Leave-one-source-out (mixed sources) ---")
    loso = leave_one_source_out(sources)

    print("\n--- Positive-only sources (detection rate) ---")
    pos = positive_only_recall(sources)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps({"leave_one_source_out": loso, "positive_only": pos}, indent=2))
    print(f"\nSaved results to {RESULTS_PATH}")

    print("\n--- Final model ---")
    train_final(sources)


if __name__ == "__main__":
    main()
