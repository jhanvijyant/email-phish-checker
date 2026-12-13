# Email Phishing and Spam Checker

A TF-IDF + Logistic Regression classifier trained on six public email corpora
(Enron, Ling, CEAS_08, SpamAssassin, Nazario, Nigerian Fraud). Label 1 = phishing or spam, label 0 = legitimate.

## Evaluation: leave-one-source-out
Each mixed-label source is held out in turn, and the model is trained on the other three.
This is stricter than a random split, which lets a model memorise one corpus's style.

| Held-out source | Precision | Recall | F1 | False positive rate |
|---|---|---|---|---|
| Enron | 0.861 | 0.836 | 0.848 | 0.119 |
| Ling | 0.850 | 0.878 | 0.864 | 0.030 |
| CEAS_08 | 0.919 | 0.855 | 0.886 | 0.095 |
| SpamAssassin | 0.798 | 0.976 | 0.878 | 0.104 |

Positive-only sources (trained on the four mixed sources, measured by detection rate):
- Nazario (phishing): 58.8%
- Nigerian Fraud: 99.2%

## Limitations
- Training data is email, not SMS or WhatsApp. Performance on short messages is not measured here.
- The "phishing" label in these corpora includes general spam, not only phishing.
- Corpora are mostly English and Western. Indian-specific scams (UPI, KYC) are underrepresented.
- Nazario recall is low, so the model misses roughly 40% of that phishing set.
- The FPR varies from 3% to 12% by source, so the threshold needs tuning for any real use.
- This is a classifier, not a URL reputation or sandbox check.

## Run
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# put the CSVs in data/email/
python train.py
python predict.py "Your account is suspended. Verify now at http://secure-login.xyz"
pytest -q
```
