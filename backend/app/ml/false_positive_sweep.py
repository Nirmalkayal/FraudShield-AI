"""Measure known-legitimate messages against the text and UPI rules."""

import os
import sys


BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BACKEND_DIR)

from app.ml.scam_text_model import scam_classifier  # noqa: E402
from app.ml.anomaly_detector import upi_detector  # noqa: E402


TEXT_CASES = [
    (
        "Bank OTP",
        "Your OTP for a transaction of Rs 2,499 is 483920. Do not share it with anyone, not even bank staff.",
    ),
    (
        "Delivery notice",
        "Your parcel is out for delivery today between 2pm and 6pm. Track it in the app.",
    ),
    (
        "Government advisory",
        "As part of Cyber Swachhta Pakhwada, CERT-In advises you to keep your devices bot free. Get the bot removal tool at https://www.csk.in",
    ),
    (
        "Salary credit",
        "Your salary of Rs 45,000 has been credited to your account ending 4321.",
    ),
    (
        "Personal text",
        "Hi, are we meeting at 5pm tomorrow? I will bring the notes.",
    ),
    (
        "UPI payment confirmation",
        "Rs 500 paid to coffeehouse@okhdfcbank. UPI reference 1234567890.",
    ),
    (
        "Bank KYC reminder",
        "Dear customer, please complete your pending KYC at your home branch to avoid service interruption.",
    ),
    (
        "Electricity bill",
        "Your electricity bill of Rs 1,240 is due on 20 December. Pay online to avoid disconnection.",
    ),
]

# Represent the transaction-based payment messages as ordinary, existing-recipient
# transfers. No context is supplied, so these rows measure only transaction rules.
UPI_CASES = [
    ("Bank OTP transaction", "merchant@okicici", 2499.0),
    ("UPI payment confirmation", "coffeehouse@okhdfcbank", 500.0),
]


def print_table(headers, rows):
    widths = [max(len(str(header)), *(len(str(row[i])) for row in rows)) for i, header in enumerate(headers)]
    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    print(separator)
    print("| " + " | ".join(str(value).ljust(widths[i]) for i, value in enumerate(headers)) + " |")
    print(separator)
    for row in rows:
        print("| " + " | ".join(str(value).ljust(widths[i]) for i, value in enumerate(row)) + " |")
    print(separator)


def main():
    print("Text classifier sweep")
    text_rows = []
    for label, message in TEXT_CASES:
        result = scam_classifier.predict(message)
        keywords = ", ".join(keyword.keyword for keyword in result.detected_keywords) or "—"
        text_rows.append((label + ": " + message, f"{result.risk_score:.1f}", result.risk_level.value,
                          result.verdict.value, keywords))
    print_table(("Message", "risk_score", "risk_level", "verdict", "keywords fired"), text_rows)

    print("\nUPI detector sweep (context=None, existing recipient)")
    upi_rows = []
    for label, recipient, amount in UPI_CASES:
        result = upi_detector.analyze(
            recipient_upi=recipient,
            amount=amount,
            context=None,
            is_new_recipient=False,
            time_of_day=None,
        )
        upi_rows.append((label, recipient, f"{amount:.2f}", f"{result.risk_score:.1f}",
                         result.risk_level.value, result.verdict.value))
    print_table(("Message", "recipient", "amount", "risk_score", "risk_level", "verdict"), upi_rows)


if __name__ == "__main__":
    main()
