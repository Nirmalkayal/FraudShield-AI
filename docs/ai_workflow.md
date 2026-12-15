# FraudShield AI — AI Workflow Documentation

## Overview

FraudShield AI uses three specialized detection engines, each targeting a different stage of the fraud attack chain. All engines produce a standardized risk score (0-100) with explainability.

---

## 1. Scam Text Classifier

### Purpose
Detects scam patterns in text messages, call transcripts, and SMS. Covers 6 major fraud categories specific to India.

### Architecture
```
Input Text
    │
    ├── Keyword Extraction (6 categories × 100+ weighted keywords)
    │       ├── digital_arrest (24 keywords)
    │       ├── kyc_scam (19 keywords)
    │       ├── financial_fraud (27 keywords)
    │       ├── lottery_scam (16 keywords)
    │       ├── impersonation (17 keywords)
    │       └── job_scam (17 keywords)
    │
    ├── Urgency/Pressure Scoring (19 patterns)
    │       e.g., "immediately", "last warning", "will be arrested"
    │
    └── Structural Analysis (6 regex patterns)
            e.g., URL detection, OTP patterns, Aadhaar patterns
```

### Risk Score Formula
```
risk_score = (keyword_score × 0.60) + (urgency_score × 0.25) + (structural_score × 0.15)
```

### Categories Detected
| Category | Example Trigger Phrases |
|----------|----------------------|
| Digital Arrest | "digital arrest", "CBI", "arrest warrant", "parcel seized" |
| KYC Scam | "kyc update", "account will be blocked", "click here to update" |
| Financial Fraud | "share OTP", "UPI PIN", "AnyDesk", "remote access" |
| Lottery Scam | "you have won", "lucky draw", "claim your prize" |
| Impersonation | "calling from bank", "SBI customer care", "TRAI" |
| Job Scam | "work from home", "daily earning", "join telegram" |

### Upgrade Path
Replace keyword engine with fine-tuned **DistilBERT** model:
1. Prepare labeled dataset of 10,000+ Indian scam/legitimate messages
2. Fine-tune `distilbert-base-uncased` using Hugging Face Trainer
3. Update `predict()` method to use transformer inference
4. Keep keyword extraction as a secondary signal

---

## 2. URL Phishing Detector

### Purpose
Analyzes URLs for phishing indicators without visiting them. Specializes in detecting impersonation of Indian banking and payment brands.

### Feature Extraction (15+ features)

| Feature | Description | Weight |
|---------|-------------|--------|
| Brand Impersonation | Domain contains brand name but isn't official | Very High |
| IP Address Usage | Domain is a raw IP instead of hostname | High |
| Suspicious TLD | Uses `.xyz`, `.icu`, `.top`, etc. | High |
| HTTPS Absence | No SSL encryption | Medium |
| Domain Entropy | Shannon entropy > 4.0 (random domain) | Medium |
| URL Length | Excessively long URLs (>100 chars) | Medium |
| @ Sign Presence | Can redirect to different domain | High |
| Subdomain Count | 3+ subdomains | Medium |
| Hyphens in Domain | 3+ hyphens | Medium |
| Digit Ratio | >30% digits in domain | Low |

### Brands Monitored (19 Indian services)
SBI, HDFC, ICICI, Axis, Kotak, PNB, BOB, Canara, Paytm, PhonePe, GPay, Amazon, Flipkart, RBI, EPFO, Income Tax, Aadhaar, DigiLocker, IRCTC

### Upgrade Path
Train a **Random Forest** classifier on the PhiUSIIL dataset:
1. Download dataset (235,000+ URLs with 54 features)
2. Extract matching lexical features
3. Train RF with cross-validation
4. Export model via `joblib`
5. Use for scoring, keep rule-based checks as safety net

---

## 3. UPI Fraud Analyzer

### Purpose
Detects UPI-specific fraud patterns including QR code scams, fake refunds, and suspicious transaction anomalies.

### Rule Engine (11 patterns)

| Pattern | Risk Points | Description |
|---------|-------------|-------------|
| "receive money" in context | 40 | QR codes SEND money, never receive |
| "scan qr to get" | 40 | Classic QR scam phrase |
| "upi pin" | 45 | PIN phishing attempt |
| "otp" in context | 30 | OTP sharing attempt |
| Fake customer care UPI handle | 20 | e.g., `customersupport@bank` |
| Very high amount + new recipient | 30 | ₹50,000+ to unknown person |
| High amount + new recipient | 20 | ₹10,000+ to unknown person |
| Unusual transaction time | 10 | 11 PM - 5 AM |
| "refund" in context | 20 | Fake refund request |
| "verify upi" | 25 | UPI verification scam |
| "small amount to verify" | 35 | Micro-transaction verification scam |

### Upgrade Path
Add **Isolation Forest** anomaly detection:
1. Collect user transaction history
2. Features: amount, time_of_day, recipient_frequency, transaction_velocity
3. Train Isolation Forest on normal transactions
4. Flag outliers as anomalies
5. Combine with rule engine scores

---

## 4. Risk Scoring Engine

### Purpose
Combines AI model outputs with community intelligence into a single, explainable risk score.

### Formula
```
composite_score = (ai_score × 0.60) + (community_score × 0.25) + (verification_score × 0.15)
```

Where:
- **AI Score**: Direct output from the relevant AI model (0-100)
- **Community Score**: Normalized from report count (1 report = 20pts, 5+ = 100pts)
- **Verification Score**: Normalized from upvotes (1 verification = 15pts, 7+ = 100pts)

### Risk Levels
| Score Range | Level | Verdict |
|-------------|-------|---------|
| 0-30 | LOW | Safe |
| 31-60 | MEDIUM | Suspicious |
| 61-85 | HIGH | Dangerous |
| 86-100 | CRITICAL | Scam |

### Explainability
Every risk score includes a `factors` array showing exactly how each signal contributed to the final score, enabling transparency and trust.
