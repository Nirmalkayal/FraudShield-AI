# 🛡️ FraudShield AI

**AI-Driven Unified Cyber Fraud Prevention and Real-Time Digital Threat Detection System**

> An intelligent multi-layer fraud prevention platform for India that protects against scam calls, phishing URLs, UPI fraud, digital arrest scams, and more.

---

## 🎯 Problem Statement

India faces an epidemic of digital fraud. People lose money because:
- They can't identify scam calls
- They trust fake officials/banks
- They click malicious links
- They don't understand UPI scams
- Existing apps only solve ONE piece of the puzzle

**FraudShield AI** is a **unified ecosystem** that breaks the fraud chain at every stage.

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
│                    AI Engine Layer                     │
│  ┌──────────┐ ┌──────────────┐ ┌────────────────────┐│
│  │Scam Text │ │URL Phishing  │ │  UPI Fraud         ││
│  │Classifier│ │Detector      │ │  Analyzer          ││
│  │(NLP)     │ │(Feature ML)  │ │  (Rules+Anomaly)   ││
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
| **AI/NLP** | DistilBERT / Transformers / scikit-learn |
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
│   │   └── ml/               # AI models
│   ├── requirements.txt
│   └── .env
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
- MongoDB (optional — works in demo mode without it)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Dashboard

```bash
cd dashboard
npm install
npm run dev
```

Dashboard: http://localhost:5173

> **Note**: The dashboard works in **demo mode** even without the backend running, using realistic fallback data.

---

## 🤖 AI Models

### 1. Scam Text Classifier
- **Method**: Weighted keyword matching + urgency scoring + structural analysis
- **Categories**: Digital Arrest, KYC Scam, Financial Fraud, Lottery Scam, Impersonation, Job Scam
- **Architecture**: Ready for DistilBERT fine-tuning upgrade

### 2. URL Phishing Detector
- **Method**: 11 lexical feature checks (entropy, brand impersonation, TLD analysis, etc.)
- **Indian Focus**: Checks against SBI, HDFC, ICICI, Paytm, PhonePe, etc.
- **Architecture**: Ready for Random Forest ML upgrade

### 3. UPI Fraud Analyzer
- **Method**: Rule-based pattern matching + behavioral anomaly detection
- **Patterns**: QR code scams, fake refunds, suspicious UPI handles, amount anomalies

### 4. Risk Scoring Engine
- **Formula**: AI Score (60%) + Community Reports (25%) + Verification (15%)
- **Output**: Composite 0-100 score with explainability factors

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
| GET | `/api/dashboard/recent` | Recent scan activity |

---

## 📝 License

Final Year Project — © 2026

---

## 🆘 Report Cybercrime

- **Website**: [cybercrime.gov.in](https://cybercrime.gov.in)
- **Helpline**: **1930**
