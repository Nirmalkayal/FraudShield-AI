"""
FraudShield AI - UPI Fraud Anomaly Detector

Rule-based + anomaly scoring system for UPI transaction fraud detection.
Identifies common UPI scam patterns specific to India:
- QR code "receive money" scams
- Fake refund requests
- Collect request abuse
- Suspicious recipient patterns
"""

import re
from datetime import datetime
from typing import List, Optional
from app.models.scan_result import (
    UPIScanResult, UPIWarning, RiskLevel, Verdict
)


class UPIFraudDetector:
    """
    UPI fraud detection engine using rule-based pattern matching
    and behavioral anomaly scoring.
    """

    def __init__(self):
        """Initialize with UPI fraud pattern rules."""

        # Scam phrases in context that indicate UPI fraud
        self.scam_context_patterns = {
            "receive money": {
                "weight": 40,
                "warning": "QR Code / Payment Link Scam Detected",
                "detail": (
                    "Scammers claim you'll 'receive' money by scanning a QR code or clicking a link. "
                    "In reality, QR codes and payment links ALWAYS SEND money, never receive. "
                    "You can only receive money via your UPI ID directly."
                ),
            },
            "scan qr to get": {
                "weight": 40,
                "warning": "QR Code Receive Scam",
                "detail": "QR codes are used to PAY money, not receive it. This is a common scam.",
            },
            "scan to collect": {
                "weight": 35,
                "warning": "Fraudulent collect request pattern",
                "detail": "Legitimate refunds are processed directly to your account, not via QR scan.",
            },
            "refund": {
                "weight": 20,
                "warning": "Possible fake refund attempt",
                "detail": (
                    "Refunds from legitimate companies are processed automatically. "
                    "You should NEVER need to 'pay' to receive a refund."
                ),
            },
            "cashback": {
                "weight": 15,
                "warning": "Possible cashback scam",
                "detail": "Real cashback is credited automatically. Never pay to receive cashback.",
            },
            "verify upi": {
                "weight": 25,
                "warning": "UPI verification scam",
                "detail": "No one needs to 'verify' your UPI. This is likely a social engineering attempt.",
            },
            "upi pin": {
                "weight": 45,
                "warning": "UPI PIN Phishing Attempt",
                "detail": (
                    "CRITICAL: Your UPI PIN should NEVER be shared with anyone. "
                    "No bank, app, or customer care will ever ask for your UPI PIN."
                ),
            },
            "otp": {
                "weight": 30,
                "warning": "OTP sharing attempt",
                "detail": "Never share OTP with anyone. OTPs are for YOUR verification only.",
            },
            "small amount to verify": {
                "weight": 35,
                "warning": "Verification payment scam",
                "detail": "Scammers ask you to send a small amount to 'verify' your account. This is fraud.",
            },
            "send ₹1": {
                "weight": 30,
                "warning": "Micro-transaction verification scam",
                "detail": "Sending even ₹1 can expose your UPI details to scammers.",
            },
            "send 1 rupee": {
                "weight": 30,
                "warning": "Micro-transaction verification scam",
                "detail": "Sending even ₹1 can expose your UPI details to scammers.",
            },
        }

        # Suspicious UPI handle patterns
        self.suspicious_upi_patterns = [
            (r".*customer.*care.*@", "Fake customer care UPI handle"),
            (r".*refund.*@", "Suspicious 'refund' UPI handle"),
            (r".*support.*@", "Suspicious 'support' UPI handle"),
            (r".*helpdesk.*@", "Suspicious 'helpdesk' UPI handle"),
            (r".*official.*@", "Self-proclaimed 'official' UPI handle"),
            (r"\d{10,}@", "UPI handle with excessive numbers"),
        ]

        # High-risk amount thresholds (in INR)
        self.high_amount_threshold = 10000
        self.very_high_amount_threshold = 50000

        self._loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def analyze(
        self,
        recipient_upi: str,
        amount: float,
        context: Optional[str] = None,
        is_new_recipient: bool = False,
        time_of_day: Optional[str] = None,
    ) -> UPIScanResult:
        """
        Analyze a UPI transaction for fraud indicators.
        
        Args:
            recipient_upi: The recipient's UPI ID
            amount: Transaction amount in INR
            context: Context/reason for the transaction
            is_new_recipient: Whether this is a first-time recipient
            time_of_day: Time of transaction (HH:MM format)
        """
        warnings: List[UPIWarning] = []
        risk_points = 0.0
        anomaly_detected = False

        # --- Rule 1: Context-based scam detection ---
        if context:
            context_lower = context.lower()
            for pattern, rule in self.scam_context_patterns.items():
                if pattern in context_lower:
                    warnings.append(UPIWarning(
                        warning=rule["warning"],
                        severity="critical" if rule["weight"] >= 35 else "high",
                        detail=rule["detail"],
                    ))
                    risk_points += rule["weight"]

        # --- Rule 2: Suspicious UPI handle ---
        upi_lower = recipient_upi.lower()
        for pattern, description in self.suspicious_upi_patterns:
            if re.match(pattern, upi_lower):
                warnings.append(UPIWarning(
                    warning="Suspicious UPI handle",
                    severity="high",
                    detail=f"{description}: {recipient_upi}",
                ))
                risk_points += 20
                break

        # --- Rule 3: High amount to new recipient ---
        if is_new_recipient:
            if amount >= self.very_high_amount_threshold:
                warnings.append(UPIWarning(
                    warning="Very high amount to new recipient",
                    severity="critical",
                    detail=f"₹{amount:,.0f} to a first-time recipient is extremely risky. "
                           "Verify the recipient through an independent channel.",
                ))
                risk_points += 30
                anomaly_detected = True
            elif amount >= self.high_amount_threshold:
                warnings.append(UPIWarning(
                    warning="High amount to new recipient",
                    severity="high",
                    detail=f"₹{amount:,.0f} to a first-time recipient. "
                           "Consider sending a small test amount first.",
                ))
                risk_points += 20
                anomaly_detected = True
            else:
                warnings.append(UPIWarning(
                    warning="New recipient",
                    severity="low",
                    detail="This is a first-time recipient. Please verify their identity.",
                ))
                risk_points += 5

        # --- Rule 4: Unusual time ---
        if time_of_day:
            try:
                hour = int(time_of_day.split(":")[0])
                if hour >= 23 or hour <= 5:
                    warnings.append(UPIWarning(
                        warning="Unusual transaction time",
                        severity="medium",
                        detail=f"Transaction at {time_of_day} is outside normal hours. "
                               "Fraudsters often pressure victims into late-night payments.",
                    ))
                    risk_points += 10
                    anomaly_detected = True
            except (ValueError, IndexError):
                pass

        # --- Rule 5: Round number large amounts (common in scams) ---
        if amount >= 1000 and amount % 1000 == 0 and amount >= 5000:
            # Common for scam amounts to be round numbers
            risk_points += 5

        # Calculate final risk score
        risk_score = round(min(risk_points, 100), 1)

        # Determine risk level and verdict
        if risk_score >= 70:
            risk_level = RiskLevel.CRITICAL
            verdict = Verdict.SCAM
        elif risk_score >= 45:
            risk_level = RiskLevel.HIGH
            verdict = Verdict.DANGEROUS
        elif risk_score >= 20:
            risk_level = RiskLevel.MEDIUM
            verdict = Verdict.SUSPICIOUS
        else:
            risk_level = RiskLevel.LOW
            verdict = Verdict.SAFE

        # Generate recommendation
        if risk_score >= 45:
            recommendation = (
                "🛑 DO NOT proceed with this transaction. Multiple fraud indicators detected. "
                "If someone is asking you to make this payment, it is very likely a scam. "
                "Report to your bank and cybercrime.gov.in."
            )
        elif risk_score >= 20:
            recommendation = (
                "⚠️ Proceed with caution. Verify the recipient independently before making this payment. "
                "Never pay to 'receive' money or for 'verification'."
            )
        else:
            recommendation = (
                "✅ No major fraud indicators detected. Always double-check the recipient's UPI ID before paying."
            )

        return UPIScanResult(
            risk_score=risk_score,
            risk_level=risk_level,
            verdict=verdict,
            warnings=warnings,
            anomaly_detected=anomaly_detected,
            recommendation=recommendation,
        )


# Global detector instance
upi_detector = UPIFraudDetector()
