"""Check one email/message with the saved model.

Usage:
    python predict.py "Your account is suspended. Verify now at http://..."
"""
import sys

from email_checker.model import MODEL_PATH, load, predict_proba

THRESHOLD = 0.5


def verdict_for(prob: float) -> str:
    if prob >= 0.8:
        return "Likely phishing/spam"
    if prob >= THRESHOLD:
        return "Suspicious"
    return "Looks legitimate"


def check(text: str, pipe=None) -> dict:
    pipe = pipe or load(MODEL_PATH)
    prob = round(float(predict_proba(pipe, [text])[0]), 3)
    return {"verdict": verdict_for(prob), "probability": prob}


result = check(" ".join(sys.argv[1:]))
print(f"Verdict: {result['verdict']}")
print(f"Phishing probability: {result['probability'] * 100:.1f}%")


