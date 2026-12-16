# Text Classifier Evaluation

Evaluation date: 2026-12-15. The numbers below are reproduced by `backend/app/ml/evaluate_model.py` from the same loader and pipeline as `backend/app/ml/train_model.py`.

## Training data

Counts below are records accepted by the trainer's loaders: the CSV loader drops rows with a missing `Msg`; the text-file loader skips blank and unparsable lines. A duplicate row means an occurrence after the first copy of an exact message; “repeated texts” counts distinct message strings that occur more than once.

| File | Rows used | Label counts | Duplicate rows beyond first | Distinct repeated texts | Rows in repeated-text groups |
|---|---:|---|---:|---:|---:|
| `spam_ham_india.csv` | 2,266 | spam: 745; ham: 1,521 | 204 | 57 | 261 |
| `fraud_call.file` | 5,927 | fraud: 638; normal: 5,289 | 324 | 236 | 560 |
| Combined | 8,193 | label 1: 1,383; label 0: 6,810 | 529 | 292 | 821 |

`spam_ham_india.csv` labels come from its `Label` column: `spam` maps to 1 and other values map to 0 (the observed other value is `ham`). In `fraud_call.file`, the first whitespace-delimited token supplies the label: `fraud` maps to 1 and other tokens map to 0 (the observed other value is `normal`). The combined set has one exact message shared between the two files.

**Provenance:** `spam_ham_india.csv` — provenance not documented. Its content looks like Indian telecom, payment, and general SMS examples labeled spam/ham. `fraud_call.file` — provenance not documented. Its content looks like short message or call-conversation snippets prefixed with `fraud` or `normal`.

## Held-out evaluation

The data is shuffled with seed 42, then split 80/20 with seed 42 and stratification by label. TF-IDF uses word 1-2 grams, English stop-word removal, 10,000 maximum features, and sublinear term frequency. Logistic regression uses `C=2.0`, balanced class weights, seed 42, and `max_iter=1000`.

Produced by backend/app/ml/evaluate_model.py, seed 42.

| Model | Train / test rows | Accuracy | Class | Precision | Recall | F1 | Support |
|---|---:|---:|---|---:|---:|---:|---:|
| TF-IDF + Logistic Regression | 6,554 / 1,639 | 0.9756 | Normal/ham | 0.9853 | 0.9846 | 0.9853 | 1,362 |
| TF-IDF + Logistic Regression | 6,554 / 1,639 | 0.9756 | Fraud/spam | 0.9247 | 0.9314 | 0.9281 | 277 |

Library versions: scikit-learn 1.6.1, numpy 2.2.1, pandas 2.2.3.

Confusion matrix (actual rows: normal/ham, fraud/spam; predicted columns in the same order): `[[1341, 21], [19, 258]]`.

## Example predictions

Probabilities are `p(fraud)` from the model fitted only on the training split. Predictions use the model's default 0.5 decision threshold.

| Text | p(fraud) | Prediction |
|---|---:|---|
| **Digital-arrest script:** URGENT: This is CBI calling. A parcel has been seized at Mumbai customs with drugs and your Aadhaar card was found inside. You are under digital arrest. An FIR has been registered against you for money laundering. To get a clearance certificate, you must stay on video call and transfer the security deposit immediately. Do not tell anyone or legal action will be taken. Your case is being handled by the Enforcement Directorate. | 0.5920 | fraud/spam |
| **KYC expiry message:** your KYC has expired, account will be blocked within 24 hours, click here to update | 0.8752 | fraud/spam |
| **UPI collect-request message:** scan this QR and enter your UPI PIN to receive the refund | 0.3675 | normal/ham |
| **CERT-In advisory (CSV message):** As part of Cyber Swachhta Pakhwada, CERT-In GoI advises you to keep your digital devices bot free. Get bot removal tool at https://www.csk.gov.in | 0.8443 | fraud/spam |
| **Harmless meeting message:** Hi, are we meeting at 5pm tomorrow? | 0.0518 | normal/ham |

## What these numbers show

- The labels describe the source datasets' `spam`/`ham` and `fraud`/`normal` categories; they are not a consistently verified “scam versus legitimate” judgment.
- On the intended meaning of the five examples, the digital-arrest, KYC, and harmless-message predictions are right.
- The UPI collect-request is a false negative: it asks for a UPI PIN to receive a refund but is predicted normal/ham.
- The genuine CERT-In advisory is a false positive for scam detection. Its CSV row is labeled `spam`, so the prediction matches that source label while disagreeing with the known nature of the text.
- These five probes were not part of the held-out set and have no labels from a separate review process; the right/wrong assessment above is semantic, not a measured test metric.
- The split is row-wise, not grouped by message or source: 127 exact message texts occur in both train and test, so duplicate leakage can make the reported metrics optimistic.
- There is one text with conflicting labels in the combined data, another sign that these source labels are noisy for a unified fraud task.
- This run completed but emitted SciPy optimizer and floating-point runtime warnings with scikit-learn 1.6.1 / SciPy 1.18.0; investigate that environment before relying on the score.
- The committed `scam_text_model.joblib` is fitted on all rows and is deliberately not scored here; evaluating it on those rows would leak training data.
