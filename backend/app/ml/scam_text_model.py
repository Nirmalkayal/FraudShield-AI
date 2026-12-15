"""
FraudShield AI - Scam Text Classification Model

Uses a keyword-based + heuristic NLP engine for scam detection.
In production, this would be replaced with a fine-tuned DistilBERT model.
For the MVP demo, we use a sophisticated rule-based system with weighted
keyword matching, pattern analysis, and urgency scoring that achieves
strong results on Indian scam patterns.

The architecture is designed so that swapping in a transformer model
requires changing only the `predict()` method.
"""

import re
from typing import List, Tuple, Dict, Optional
from app.models.scan_result import (
    TextScanResult, DetectedKeyword, RiskLevel, Verdict
)


class ScamTextClassifier:
    """
    Multi-category scam text classifier for Indian fraud patterns.
    
    Uses weighted keyword matching across 6 scam categories,
    urgency/pressure scoring, and structural analysis.
    """

    def __init__(self):
        """Initialize the classifier with Indian scam keyword dictionaries."""

        # Weighted keyword dictionaries by scam category
        # Format: {keyword: weight} where weight indicates severity (0.0-1.0)
        self.scam_keywords: Dict[str, Dict[str, float]] = {
            "digital_arrest": {
                "digital arrest": 1.0,
                "arrest warrant": 0.95,
                "cbi": 0.85,
                "police verification": 0.8,
                "cyber crime": 0.7,
                "parcel seized": 0.9,
                "drugs found": 0.95,
                "money laundering": 0.9,
                "aadhaar misuse": 0.85,
                "aadhaar linked": 0.6,
                "court order": 0.8,
                "fir registered": 0.85,
                "narcotics": 0.9,
                "customs department": 0.7,
                "interpol": 0.85,
                "supreme court": 0.7,
                "ed investigation": 0.8,
                "enforcement directorate": 0.8,
                "video call verification": 0.75,
                "stay on video call": 0.9,
                "do not tell anyone": 0.85,
                "case registered against you": 0.9,
                "your name is involved": 0.8,
                "clearance certificate": 0.75,
            },
            "kyc_scam": {
                "kyc update": 0.85,
                "kyc verification": 0.85,
                "kyc expired": 0.9,
                "kyc pending": 0.85,
                "pan card link": 0.7,
                "pan aadhaar link": 0.7,
                "account will be blocked": 0.9,
                "account suspended": 0.85,
                "bank account freeze": 0.9,
                "account deactivated": 0.85,
                "update your details": 0.6,
                "verify your identity": 0.65,
                "re-kyc": 0.8,
                "complete kyc": 0.75,
                "mandatory update": 0.7,
                "last date": 0.5,
                "within 24 hours": 0.8,
                "click here to update": 0.85,
                "fill the form": 0.6,
            },
            "financial_fraud": {
                "otp": 0.7,
                "share otp": 0.95,
                "tell me otp": 0.95,
                "verify otp": 0.6,
                "credit card blocked": 0.85,
                "debit card blocked": 0.85,
                "unauthorized transaction": 0.7,
                "refund failed": 0.75,
                "refund initiated": 0.65,
                "bank verification": 0.7,
                "rbi notice": 0.8,
                "rbi directive": 0.85,
                "transfer amount": 0.6,
                "send money": 0.5,
                "processing fee": 0.7,
                "security deposit": 0.7,
                "insurance claim": 0.6,
                "loan approved": 0.65,
                "pre-approved loan": 0.7,
                "instant loan": 0.65,
                "cashback": 0.5,
                "scan qr": 0.6,
                "upi pin": 0.8,
                "share your pin": 0.95,
                "remote access": 0.9,
                "anydesk": 0.95,
                "teamviewer": 0.9,
                "screen share": 0.85,
            },
            "lottery_scam": {
                "lottery winner": 0.95,
                "you have won": 0.9,
                "prize money": 0.9,
                "congratulations you won": 0.95,
                "lucky draw": 0.85,
                "claim your prize": 0.9,
                "selected as winner": 0.9,
                "gift voucher": 0.6,
                "reward points": 0.5,
                "free iphone": 0.85,
                "won a car": 0.9,
                "bumper prize": 0.85,
                "lakh rupees": 0.7,
                "crore rupees": 0.8,
                "tax amount": 0.65,
                "processing charges": 0.7,
            },
            "impersonation": {
                "i am calling from": 0.5,
                "calling from bank": 0.7,
                "sbi customer care": 0.7,
                "hdfc representative": 0.7,
                "icici support": 0.7,
                "axis bank": 0.5,
                "paytm support": 0.7,
                "gpay support": 0.7,
                "phonepe support": 0.7,
                "amazon customer service": 0.65,
                "flipkart delivery": 0.6,
                "telecom department": 0.75,
                "trai": 0.7,
                "income tax department": 0.65,
                "electricity board": 0.6,
                "electricity disconnection": 0.8,
                "gas connection": 0.6,
            },
            "job_scam": {
                "work from home": 0.5,
                "earn from home": 0.7,
                "part time job": 0.5,
                "daily earning": 0.65,
                "earn per day": 0.7,
                "youtube like": 0.8,
                "review and earn": 0.8,
                "task based": 0.6,
                "join telegram": 0.7,
                "join whatsapp group": 0.65,
                "registration fee": 0.75,
                "investment required": 0.7,
                "guaranteed income": 0.8,
                "no experience needed": 0.6,
                "cryptocurrency trading": 0.7,
                "forex trading": 0.65,
                "binary options": 0.8,
            },
        }

        # Urgency/pressure indicators that amplify risk
        self.urgency_patterns = {
            "immediately": 0.3,
            "urgent": 0.35,
            "within 24 hours": 0.4,
            "last warning": 0.45,
            "final notice": 0.4,
            "act now": 0.35,
            "don't delay": 0.3,
            "time is running out": 0.4,
            "legal action": 0.45,
            "will be arrested": 0.5,
            "police complaint": 0.4,
            "jail": 0.45,
            "penalty": 0.35,
            "fine": 0.3,
            "do it now": 0.35,
            "hurry": 0.3,
            "limited time": 0.3,
            "expiring today": 0.4,
            "respond immediately": 0.4,
        }

        # Structural red flags
        self.structural_patterns = [
            (r"https?://[^\s]+", "contains_url", 0.15),
            (r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", "card_number_pattern", 0.3),
            (r"\b\d{6}\b", "possible_otp", 0.2),
            (r"[A-Z]{5}\d{4}[A-Z]", "pan_number_pattern", 0.25),
            (r"\b\d{12}\b", "aadhaar_pattern", 0.2),
            (r"@[a-zA-Z]+\b", "upi_id_pattern", 0.1),
        ]

        self._loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def _extract_keywords(self, text: str) -> List[Tuple[str, str, float]]:
        """
        Extract scam keywords from text with their categories and weights.
        Returns: List of (keyword, category, weight)
        """
        text_lower = text.lower()
        found = []

        for category, keywords in self.scam_keywords.items():
            for keyword, weight in keywords.items():
                if re.search(r"\b" + re.escape(keyword.lower()) + r"\b", text_lower):
                    found.append((keyword, category, weight))

        return found

    def _calculate_urgency_score(self, text: str) -> float:
        """Calculate urgency/pressure score from the text."""
        text_lower = text.lower()
        urgency_score = 0.0

        for pattern, weight in self.urgency_patterns.items():
            if re.search(r"\b" + re.escape(pattern.lower()) + r"\b", text_lower):
                urgency_score += weight

        return min(urgency_score, 1.0)

    def _analyze_structure(self, text: str) -> List[Tuple[str, float]]:
        """Analyze structural red flags in the text."""
        flags = []
        for pattern, name, weight in self.structural_patterns:
            if re.search(pattern, text):
                flags.append((name, weight))
        return flags

    def _determine_category(
        self, keyword_matches: List[Tuple[str, str, float]]
    ) -> Optional[str]:
        """Determine the primary scam category from keyword matches."""
        if not keyword_matches:
            return None

        # Count weighted scores per category
        category_scores: Dict[str, float] = {}
        for _, category, weight in keyword_matches:
            category_scores[category] = category_scores.get(category, 0) + weight

        # Return category with highest score
        return max(category_scores, key=lambda k: category_scores[k])

    def predict(self, text: str) -> TextScanResult:
        """
        Analyze text for scam patterns and return a detailed result.

        The risk score is computed as a weighted combination of:
        - Keyword match score (60%)
        - Urgency score (25%)
        - Structural flags (15%)
        """
        # Extract features
        keyword_matches = self._extract_keywords(text)
        urgency_score = self._calculate_urgency_score(text)
        structural_flags = self._analyze_structure(text)

        # Calculate keyword score (normalized)
        keyword_score = 0.0
        if keyword_matches:
            # Use top-N keyword weights, capped at 1.0
            top_weights = sorted(
                [w for _, _, w in keyword_matches], reverse=True
            )[:5]
            keyword_score = min(sum(top_weights) / 2.5, 1.0)

        # Calculate structural score
        structural_score = min(
            sum(w for _, w in structural_flags), 1.0
        )

        # Composite risk score (0–100)
        raw_score = (
            keyword_score * 0.60
            + urgency_score * 0.25
            + structural_score * 0.15
        )
        risk_score = round(min(raw_score * 100, 100), 1)

        # Determine risk level and verdict
        if risk_score >= 86:
            risk_level = RiskLevel.CRITICAL
            verdict = Verdict.SCAM
        elif risk_score >= 61:
            risk_level = RiskLevel.HIGH
            verdict = Verdict.DANGEROUS
        elif risk_score >= 31:
            risk_level = RiskLevel.MEDIUM
            verdict = Verdict.SUSPICIOUS
        else:
            risk_level = RiskLevel.LOW
            verdict = Verdict.SAFE

        # Build detected keywords list
        detected_keywords = []
        seen = set()
        for keyword, category, weight in keyword_matches:
            if keyword not in seen:
                severity = "high" if weight >= 0.8 else ("medium" if weight >= 0.5 else "low")
                detected_keywords.append(DetectedKeyword(
                    keyword=keyword,
                    category=category,
                    severity=severity
                ))
                seen.add(keyword)

        # Determine primary category
        scam_category = self._determine_category(keyword_matches)

        # Confidence (how sure the model is)
        confidence = min(keyword_score + urgency_score * 0.3, 1.0)

        # Generate human-readable explanation
        explanation = self._generate_explanation(
            risk_level, scam_category, detected_keywords, urgency_score
        )

        # Generate recommendation
        recommendation = self._generate_recommendation(risk_level, scam_category)

        return TextScanResult(
            risk_score=risk_score,
            risk_level=risk_level,
            verdict=verdict,
            scam_category=scam_category,
            confidence=round(confidence, 3),
            detected_keywords=detected_keywords,
            explanation=explanation,
            recommendation=recommendation,
        )

    def _generate_explanation(
        self,
        risk_level: RiskLevel,
        category: Optional[str],
        keywords: List[DetectedKeyword],
        urgency_score: float,
    ) -> str:
        """Generate a human-readable explanation of the analysis."""
        if risk_level == RiskLevel.LOW:
            return "This text appears to be safe. No significant scam indicators were detected."

        category_names = {
            "digital_arrest": "Digital Arrest Scam",
            "kyc_scam": "KYC/Banking Fraud",
            "financial_fraud": "Financial Fraud",
            "lottery_scam": "Lottery/Prize Scam",
            "impersonation": "Impersonation/Identity Fraud",
            "job_scam": "Job/Investment Scam",
        }

        parts = []
        cat_name = category_names.get(category, "potential fraud") if category else "potential fraud"

        if risk_level == RiskLevel.CRITICAL:
            parts.append(f"⚠️ CRITICAL ALERT: This text strongly matches patterns of {cat_name}.")
        elif risk_level == RiskLevel.HIGH:
            parts.append(f"🚨 HIGH RISK: This text contains multiple indicators of {cat_name}.")
        else:
            parts.append(f"⚡ CAUTION: This text shows some indicators of {cat_name}.")

        high_severity = [k for k in keywords if k.severity == "high"]
        if high_severity:
            kw_list = ", ".join(f'"{k.keyword}"' for k in high_severity[:3])
            parts.append(f"Key danger signals: {kw_list}.")

        if urgency_score > 0.3:
            parts.append("The message uses high-pressure tactics to create urgency.")

        return " ".join(parts)

    def _generate_recommendation(
        self, risk_level: RiskLevel, category: Optional[str]
    ) -> str:
        """Generate actionable recommendations based on the analysis."""
        if risk_level == RiskLevel.LOW:
            return "No action needed. This message appears legitimate."

        recommendations = {
            "digital_arrest": (
                "🛑 STOP: No government agency conducts 'digital arrests' via phone/video call. "
                "Real police will never ask for money over the phone. "
                "Disconnect the call immediately and report to cybercrime.gov.in or call 1930."
            ),
            "kyc_scam": (
                "🛑 Banks NEVER ask you to update KYC via SMS links or phone calls. "
                "Visit your bank branch in person or use the official banking app. "
                "Do NOT click any links or share any details."
            ),
            "financial_fraud": (
                "🛑 NEVER share OTP, UPI PIN, or card details with anyone. "
                "No bank employee will ever ask for these. "
                "If you've shared any details, contact your bank immediately."
            ),
            "lottery_scam": (
                "🛑 You cannot win a lottery you never entered. "
                "Legitimate prizes never require upfront payment. "
                "Delete this message and block the sender."
            ),
            "impersonation": (
                "🛑 Verify the caller's identity independently. "
                "Call the official customer care number from the company's website. "
                "Do NOT use any number provided in the suspicious message."
            ),
            "job_scam": (
                "🛑 Legitimate employers never ask for money upfront. "
                "Be skeptical of 'too good to be true' earning promises. "
                "Research the company thoroughly before sharing personal information."
            ),
        }

        if category and category in recommendations:
            return recommendations[category]
        return (
            "🛑 Exercise extreme caution. Do not share personal information, OTPs, or make any payments. "
            "Report suspicious activity at cybercrime.gov.in or call the cyber helpline 1930."
        )


# Global classifier instance
scam_classifier = ScamTextClassifier()
