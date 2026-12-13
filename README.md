# Email Phishing and Spam Checker

A TF-IDF + Logistic Regression classifier trained on six public email corpora
(Enron, Ling, CEAS_08, SpamAssassin, Nazario, Nigerian Fraud). Label 1 = phishing or spam, label 0 = legitimate.

Evaluated with **leave-one-source-out** testing: the model is trained on three of the four mixed corpora and tested on the fourth, so it has to generalize across sources.

| Held-out source | Precision | Recall | F1 | False positive rate |
|---|---|---|---|---|
| Enron | 0.861 | 0.836 | 0.848 | 11.9% |
| Ling | 0.850 | 0.878 | 0.864 | 3.0% |
| CEAS_08 | 0.919 | 0.855 | 0.886 | 9.5% |
| SpamAssassin | 0.798 | 0.976 | 0.878 | 10.4% |

Positive-only sources (phishing or spam examples only, so the metric is detection rate):

- Nazario (phishing): **58.8%** detected
- Nigerian Fraud: **99.2%** detected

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
