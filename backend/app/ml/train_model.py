"""
FraudShield AI - Text Classifier Model Trainer

Loads spam_ham_india.csv and fraud_call.file, combines them, trains
a machine learning classification pipeline (TF-IDF + Logistic Regression),
evaluates it, and serializes the pipeline using joblib.
"""

import os
import re
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import joblib

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CSV_PATH = os.path.join(BASE_DIR, "spam_ham_india.csv")
FILE_PATH = os.path.join(BASE_DIR, "fraud_call.file")
MODEL_OUTPUT_PATH = os.path.join(BASE_DIR, "backend", "app", "ml", "scam_text_model.joblib")


def load_csv_dataset(path: str) -> pd.DataFrame:
    """Load spam_ham_india.csv."""
    print(f"📄 Loading CSV dataset from: {path}")
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV file not found at {path}")

    df = pd.read_csv(path)
    # Standardize columns
    df = df.dropna(subset=['Msg'])
    df['text'] = df['Msg'].astype(str)
    df['label'] = df['Label'].apply(lambda x: 1 if str(x).strip().lower() == 'spam' else 0)
    return pd.DataFrame(df[['text', 'label']])


def load_file_dataset(path: str) -> pd.DataFrame:
    """Load fraud_call.file (whitespace-separated)."""
    print(f"📄 Loading text dataset from: {path}")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Text file not found at {path}")

    texts = []
    labels = []
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            # Split by first block of whitespace
            parts = re.split(r'\s+', line, maxsplit=1)
            if len(parts) == 2:
                lbl = 1 if parts[0].strip().lower() == 'fraud' else 0
                labels.append(lbl)
                texts.append(parts[1])
            else:
                print(f"⚠️ Warning: Could not parse line {line_num} in {path}")

    df = pd.DataFrame({'text': texts, 'label': labels})
    return df


def main():
    # 1. Load datasets
    df_csv = load_csv_dataset(CSV_PATH)
    df_file = load_file_dataset(FILE_PATH)

    # Combine datasets
    df = pd.concat([df_csv, df_file], ignore_index=True)
    print(f"✅ Combined dataset size: {len(df)} samples")
    print(f"   - Normal/Ham (0): {sum(df['label'] == 0)}")
    print(f"   - Spam/Fraud (1): {sum(df['label'] == 1)}")

    # Shuffle dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    X = df['text']
    y = df['label']

    # 2. Train-test split for evaluation
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print("\n⚙️ Building pipeline (TF-IDF + Logistic Regression)...")
    # Using TF-IDF with word and character n-grams to catch obfuscation
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words='english',
            max_features=10000,
            sublinear_tf=True
        )),
        ('clf', LogisticRegression(
            C=2.0,
            class_weight='balanced',
            random_state=42,
            max_iter=1000
        ))
    ])

    print("🏋️ Training pipeline for evaluation...")
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    print("\n📊 Evaluation Results:")
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["Normal", "Fraud"]))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    # 3. Train on complete dataset
    print("\n🏋️ Training pipeline on FULL dataset...")
    pipeline.fit(X, y)

    # Save model
    print(f"💾 Saving trained pipeline to: {MODEL_OUTPUT_PATH}")
    joblib.dump(pipeline, MODEL_OUTPUT_PATH)
    print("✅ Model saved successfully!")


if __name__ == "__main__":
    main()
