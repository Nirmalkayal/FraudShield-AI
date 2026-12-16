# 🛡️ FraudShield AI

**Rule-based fraud detection and community reporting application**

> A FastAPI backend and Vite dashboard for checking text, URLs, UPI transactions, and reported phone numbers.

---

## 🎯 Problem Statement

India faces an epidemic of digital fraud. People lose money because:
- They can't identify scam calls
- They trust fake officials/banks
- They click malicious links
- They don't understand UPI scams
- Existing apps only solve ONE piece of the puzzle

**FraudShield AI** provides one dashboard for text, URL, UPI, and phone-number checks.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Web Dashboard (Vite)                 │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐│
│  │Scan Center│ │Dashboard │ │Fraud Map │ │Community││
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬────┘│
│       │             │            │             │      │
├───────┴─────────────┴────────────┴─────────────┴──────┤
│                   REST API (FastAPI)                   │
│  ┌──────────────┐ ┌─────────────┐ ┌─────────────────┐│
│  │  /api/scan/*  │ │/api/community│ │ /api/dashboard  ││
│  └──────┬───────┘ └──────┬──────┘ └───────┬─────────┘│
│         │                │                │           │
├─────────┴────────────────┴────────────────┴───────────┤
│                  Detection Engine Layer                 │
│  ┌──────────┐ ┌──────────────┐ ┌────────────────────┐│
│  │Scam Text │ │URL Phishing  │ │  UPI Fraud         ││
│  │Classifier│ │Detector      │ │  Analyzer          ││
│  │(Rules)   │ │(Lexical)     │ │  (Rules)           ││
│  └──────────┘ └──────────────┘ └────────────────────┘│
│                                                       │
│  ┌──────────────────┐  ┌──────────────────────────┐  │
│  │  Risk Scorer      │  │ Fraud Intelligence       │  │
│  │  (Composite 0-100)│  │ (Heatmap + Trending)     │  │
│  └──────────────────┘  └──────────────────────────┘  │
│                                                       │
├───────────────────────────────────────────────────────┤
│                 MongoDB Database                       │
│  ┌──────┐ ┌──────────────┐ ┌──────────┐ ┌─────────┐ │
│  │Users │ │Fraud Reports │ │Scan Results│ │Numbers │ │
│  └──────┘ └──────────────┘ └──────────┘ └─────────┘ │
└───────────────────────────────────────────────────────┘
```

---

## 🚀 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.11+ / FastAPI |
| **Database** | MongoDB (Motor async driver) |
| **Detection** | Rule-based detectors; TF-IDF + logistic regression for offline evaluation only |
| **Frontend** | Vite + Vanilla JS |
| **Auth** | JWT (python-jose + bcrypt) |
| **Styling** | CSS Custom Properties + Glassmorphism |

---

## 📦 Project Structure

```
FraudShield (FYP)/
├── backend/                  # Python FastAPI backend
│   ├── app/
│   │   ├── main.py           # FastAPI app entry
│   │   ├── core/             # Config, DB, Security
│   │   ├── models/           # Pydantic schemas
│   │   ├── routers/          # API routes
│   │   ├── services/         # Business logic
│   │   └── ml/               # Rule detectors and offline model files
│   ├── requirements.txt
│   └── .env.example
├── dashboard/                # Vite web dashboard
│   ├── index.html
│   ├── src/
│   │   ├── main.js
│   │   ├── components/
│   │   ├── services/
│   │   └── data/
│   └── package.json
└── docs/                     # Documentation
```

---

## 🔧 Setup & Run

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB (optional; database-backed history and community features require it)

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
cp .env.example .env
# Set JWT_SECRET_KEY in .env to a long random string.
# For a local development run instead, set DEBUG=true (uses an ephemeral JWT secret).
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

The frontend proxies `/api` to port 8000, so the backend must run there.

### Dashboard

```bash
cd dashboard
npm install
npm run dev
```

Dashboard: http://localhost:5173

Scanner requests show an error card when the backend cannot be reached. Sample map and chart data is labeled in the dashboard.

---

## 🤖 AI Models

### What is machine learning here

The served scan path uses rule-based detectors in `backend/app/ml/scam_text_model.py`, `url_phishing_model.py`, and `anomaly_detector.py`. The trained TF-IDF and logistic-regression model in `backend/app/ml/scam_text_model.joblib` is evaluated offline and is not loaded to serve scans. In [the held-out evaluation](docs/model_evaluation.md), its 97% accuracy measures its source spam/ham and fraud/normal labeling task; it predicts a UPI collect-request scam as normal and a genuine CERT-In advisory as fraud.

### 1. Scam Text Classifier
- **Method**: Weighted keyword matching + urgency scoring + structural analysis
- **Categories**: Digital Arrest, KYC Scam, Financial Fraud, Lottery Scam, Impersonation, Job Scam
- **Serving path**: Rule-based; it does not load the TF-IDF model artifact

### 2. URL Phishing Detector
- **Method**: 11 lexical feature checks (entropy, brand impersonation, TLD analysis, etc.)
- **Indian Focus**: Checks against SBI, HDFC, ICICI, Paytm, PhonePe, etc.
- **Serving path**: Lexical rules; URLs are analyzed without being fetched

### 3. UPI Fraud Analyzer
- **Method**: Rule-based pattern matching + behavioral anomaly detection
- **Patterns**: QR code scams, fake refunds, suspicious UPI handles, amount anomalies

### 4. Risk Scoring Engine
- **Formula**: For phone lookups with community reports, a deterministic base score (currently 50, weighted 60%) + normalized community reports (25%) + normalized report verifications (15%), capped at 100.
- **Output**: Composite 0-100 phone lookup score. Text, URL, and UPI scans return their detector scores directly.

## Known Limitations

- The served scan path uses rules; the trained text classifier is evaluated offline and is not used for predictions.
- The offline model has measured failures: it misses a UPI collect-request scam and flags a genuine CERT-In advisory; see [model evaluation](docs/model_evaluation.md).
- The UI has no login, so scans are anonymous; `/api/dashboard/recent` returns scan metadata without scanned text.
- An unknown phone number means no community reports were found, not that the number is safe.
- The fraud map covers 30 states and uses sample data until reports are recorded in at least five states.
- The API has no rate limiting.
- URL detection is lexical: the application does not fetch or resolve the submitted URL.
- The eight legitimate messages in [the false-positive sweep](docs/false_positive_sweep.md) score low (0.0–19.8); bank OTP is highest, with regression coverage in `backend/tests/test_false_positives.py`.

---

## 🇮🇳 India-Specific Features

- **Digital Arrest Scam Detection** — Detects CBI/police impersonation scripts
- **KYC Fraud Detection** — Catches fake bank KYC update messages
- **UPI QR Code Scam Alerts** — Warns when QR codes claim to "receive" money
- **India Fraud Heatmap** — State-wise fraud density visualization
- **Cybercrime Helpline Integration** — Links to cybercrime.gov.in and 1930

---

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/scan/text` | Analyze text for scam patterns |
| POST | `/api/scan/url` | Check URL for phishing |
| POST | `/api/scan/upi` | Check UPI transaction for fraud |
| POST | `/api/scan/number` | Phone number risk lookup |
| POST | `/api/community/report` | Submit fraud report |
| GET | `/api/community/trending` | Trending scam numbers |
| GET | `/api/community/heatmap` | Geographic fraud data |
| GET | `/api/dashboard/stats` | Dashboard statistics |
| GET | `/api/dashboard/recent` | Recent scan metadata; scanned text is not returned |

---

## 📝 License

Final Year Project — © 2026

---

## 🆘 Report Cybercrime

- **Website**: [cybercrime.gov.in](https://cybercrime.gov.in)
- **Helpline**: **1930**
