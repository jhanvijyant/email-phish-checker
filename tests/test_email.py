import pandas as pd

from email_checker.data import load_source
from email_checker.model import fit, predict_proba
from predict import verdict_for


def test_load_source_has_expected_schema(tmp_path):
    csv = tmp_path / "Toy.csv"
    pd.DataFrame(
        {"subject": ["hi", None], "body": ["hello there", "bye"], "label": [0, 1]}
    ).to_csv(csv, index=False)
    df = load_source("Toy", data_dir=tmp_path)
    assert list(df.columns) == ["source", "text", "label"]
    assert set(df["label"]) == {0, 1}


def test_load_source_drops_duplicates(tmp_path):
    csv = tmp_path / "Dup.csv"
    pd.DataFrame(
        {"subject": ["a", "a"], "body": ["same body", "same body"], "label": [1, 1]}
    ).to_csv(csv, index=False)
    df = load_source("Dup", data_dir=tmp_path)
    assert len(df) == 1


def test_model_separates_obvious_classes():
    texts = [
        "verify your account now click the link urgent suspended",
        "your password expired login here immediately to avoid closure",
        "lottery winner claim your prize send bank details",
        "meeting notes attached please review before tomorrow",
        "lunch on thursday at noon in the cafeteria",
        "project status update and next steps for the sprint",
    ]
    labels = [1, 1, 1, 0, 0, 0]
    pipe = fit(texts, labels)
    p_phish, p_legit = predict_proba(pipe, [
        "urgent verify your account password now",
        "please review the sprint notes from the meeting",
    ])
    assert p_phish > p_legit


def test_verdict_thresholds():
    assert verdict_for(0.9) == "Likely phishing/spam"
    assert verdict_for(0.6) == "Suspicious"
    assert verdict_for(0.1) == "Looks legitimate"
