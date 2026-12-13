# Phish Lens

An explainable phishing checker. It scores a pasted email or SMS with a text classifier, then shows the specific signals behind the score, such as lookalike domains, raw IP links, and urgency wording.

cd C:\Users\jhanv\Downloads\email-phish-checker\email-phish-checker
New-Item -ItemType Directory -Force docs
Copy-Item "C:\Users\jhanv\OneDrive\Pictures\Screenshots\Screenshot 2026-12-13 183137.png" docs\screenshot.png

**Highlights**

- Evaluated with **leave-one-source-out** testing: trained on three corpora, tested on the fourth.
- F1 of **0.85 to 0.89** across four held-out mixed corpora.
- Rule engine that names the rule behind every warning. No URL is ever opened or sent to an API.
- Tested with pytest. Streamlit UI, CLI, and report export.

## Results

| Held-out source | Precision | Recall | F1 | False positive rate |
|---|---|---|---|---|
| Enron | 0.861 | 0.836 | 0.848 | 11.9% |
| Ling | 0.850 | 0.878 | 0.864 | 3.0% |
| CEAS_08 | 0.919 | 0.855 | 0.886 | 9.5% |
| SpamAssassin | 0.798 | 0.976 | 0.878 | 10.4% |

Phishing-only sources (detection rate, since they have no legitimate examples):

- Nazario: 58.8%
- Nigerian Fraud: 99.2%

Numbers are reproduced by `python train.py` and saved to `models/cross_source_results.json`.

## Known gaps

I measured these and have not fixed them yet:

1. **Phishing recall on Nazario is 58.8%.** About 41% of those samples are missed. This is the main thing to improve.
2. **Negation is not handled.** "Your OTP is 482913. Do not share it with anyone." can be flagged as suspicious.
3. **SpamAssassin precision is 0.798.** About one in five flagged messages was legitimate.
4. **No SMS or Hinglish evaluation.** I only tested a few examples by hand.
5. **Score uses text only.** Headers, sender domains, and link destinations are not part of the model.

## Design decisions

- **Score and rules are separate.** Adding URL features to the classifier did not help in my tests, so the classifier stays text-only. The rules explain the message without changing the score.
- **Leave-one-source-out, not a random split.** A random split can reward a model for learning one dataset's style. Holding out whole sources is a stricter check.
- **No network calls.** Scanning a suspicious link cannot reach the user's machine or any third-party service.
- **Output is HTML-escaped.** Pasted text cannot inject script into the page.

## How it works

```
email_checker/
  data.py       loads each corpus into one schema: source, text, label
  model.py      TF-IDF + logistic regression, saved with joblib
  explain.py    rules for links and phrases, no I/O
predict.py      command-line checker
train.py        training and leave-one-source-out evaluation
app.py          Streamlit UI
tests/          pytest suite
```

## Reproduce

```bash
git clone https://github.com/jhanvijyant/email-phish-checker.git
cd email-phish-checker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Place these CSVs in `data/email/`: `Enron.csv`, `Ling.csv`, `CEAS_08.csv`, `SpamAssasin.csv`, `Nazario.csv`, `Nigerian_Fraud.csv`. Each needs a `label` column (1 = phishing/spam, 0 = legitimate) and a `body` column. Datasets are not included. Check each license before use.

```bash
python train.py
python predict.py "Your account will be locked. Verify at http://paypa1.com/login"
python -m streamlit run app.py
python -m pytest
```

## Roadmap

1. Improve phishing recall, starting with the Nazario gap.
2. Add negation handling for security notices.
3. Add SMS and Hinglish evaluation.
4. Parse email headers (SPF, DKIM, DMARC) from `.eml` files.
5. Tune the threshold on a separate holdout source, so the reported numbers are not optimistic.

## License

MIT
