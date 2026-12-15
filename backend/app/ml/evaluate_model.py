"""Evaluate the rule-free text pipeline on a held-out, stratified split.

This rebuilds the training data and pipeline from train_model.py without
loading or writing the committed model artifact. That artifact was fitted on
every row, so scoring it on these same rows would leak training data.
"""

import os
import sys

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))

from app.ml.train_model import CSV_PATH, FILE_PATH, load_csv_dataset, load_file_dataset  # noqa: E402


EXAMPLE_TEXTS = [
    (
        "Digital-arrest script",
        "URGENT: This is CBI calling. A parcel has been seized at Mumbai customs with drugs and your Aadhaar card was found inside. You are under digital arrest. An FIR has been registered against you for money laundering. To get a clearance certificate, you must stay on video call and transfer the security deposit immediately. Do not tell anyone or legal action will be taken. Your case is being handled by the Enforcement Directorate.",
    ),
    (
        "KYC expiry message",
        "your KYC has expired, account will be blocked within 24 hours, click here to update",
    ),
    (
        "UPI collect-request message",
        "scan this QR and enter your UPI PIN to receive the refund",
    ),
    (
        "CERT-In advisory (CSV message)",
        "As part of Cyber Swachhta Pakhwada, CERT-In GoI advises you to keep your digital devices bot free. Get bot removal tool at https://www.csk.gov.in",
    ),
    (
        "Harmless meeting message",
        "Hi, are we meeting at 5pm tomorrow?",
    ),
]


def duplicate_counts(messages):
    """Return extra duplicate rows and distinct message texts that repeat."""
    series = pd.Series(messages, dtype="string")
    repeated = series.duplicated(keep=False)
    return int(series.duplicated(keep="first").sum()), int(series[repeated].nunique())


def build_pipeline():
    """Build the same TF-IDF and logistic regression pipeline as the trainer."""
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_features=10000,
            sublinear_tf=True,
        )),
        ("clf", LogisticRegression(
            C=2.0,
            class_weight="balanced",
            random_state=42,
            max_iter=1000,
        )),
    ])


def print_dataset_summary(csv_data, file_data, combined):
    sources = [
        ("spam_ham_india.csv", csv_data),
        ("fraud_call.file", file_data),
        ("Combined", combined),
    ]
    print("Dataset summary (label 0=normal/ham, label 1=fraud/spam)")
    print(f"{'Source':<24} {'Rows':>6} {'Label 0':>9} {'Label 1':>9} {'Duplicate rows':>16} {'Repeated texts':>15}")
    for name, data in sources:
        duplicate_rows, repeated_texts = duplicate_counts(data["text"])
        label_counts = data["label"].value_counts()
        print(
            f"{name:<24} {len(data):>6} {int(label_counts.get(0, 0)):>9} "
            f"{int(label_counts.get(1, 0)):>9} {duplicate_rows:>16} {repeated_texts:>15}"
        )


def main():
    csv_data = load_csv_dataset(CSV_PATH)
    file_data = load_file_dataset(FILE_PATH)
    combined = pd.concat([csv_data, file_data], ignore_index=True)

    print_dataset_summary(csv_data, file_data, combined)

    # Match train_model.py's shuffle before its fixed-seed stratified split.
    combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)
    x_train, x_test, y_train, y_test = train_test_split(
        combined["text"],
        combined["label"],
        test_size=0.2,
        random_state=42,
        stratify=combined["label"],
    )

    model = build_pipeline()
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    report = classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["Normal/ham", "Fraud/spam"],
        output_dict=True,
        zero_division=0,
    )
    accuracy = accuracy_score(y_test, predictions)

    metrics = pd.DataFrame([
        {
            "Class": label,
            "Precision": report[label]["precision"],
            "Recall": report[label]["recall"],
            "F1": report[label]["f1-score"],
            "Support": int(report[label]["support"]),
        }
        for label in ("Normal/ham", "Fraud/spam")
    ])
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])

    print("\nHeld-out evaluation")
    print(f"Model: TF-IDF (1-2 grams, max_features=10000, sublinear_tf) + LogisticRegression(C=2.0, class_weight=balanced)")
    print(f"Split sizes: train={len(x_train)}, test={len(x_test)}; accuracy={accuracy:.4f}")
    print(metrics.to_string(index=False, formatters={
        "Precision": "{:.4f}".format,
        "Recall": "{:.4f}".format,
        "F1": "{:.4f}".format,
    }))
    print("Confusion matrix (actual rows: normal/ham, fraud/spam; predicted columns in same order):")
    print(pd.DataFrame(matrix, index=["Actual normal/ham", "Actual fraud/spam"],
                       columns=["Pred normal/ham", "Pred fraud/spam"]).to_string())

    fraud_column = list(model.classes_).index(1)
    probabilities = model.predict_proba([text for _, text in EXAMPLE_TEXTS])[:, fraud_column]
    predictions = model.predict([text for _, text in EXAMPLE_TEXTS])
    examples = pd.DataFrame([
        {
            "Text": name,
            "p(fraud)": probability,
            "Prediction": "fraud/spam" if prediction == 1 else "normal/ham",
        }
        for (name, _), probability, prediction in zip(EXAMPLE_TEXTS, probabilities, predictions)
    ])
    print("\nExample predictions (model fit on training split only)")
    print(examples.to_string(index=False, formatters={"p(fraud)": "{:.4f}".format}))


if __name__ == "__main__":
    main()
