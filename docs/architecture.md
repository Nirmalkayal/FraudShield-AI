# FraudShield AI — System Architecture

## High-Level Architecture

```mermaid
graph TB
    subgraph Client["🌐 Web Dashboard (Vite + Vanilla JS)"]
        UI[UI Components]
        API_SVC[API Service Layer]
    end

    subgraph Server["⚡ FastAPI Backend"]
        ROUTER[API Routers]
        AUTH[Auth Middleware]
        
        subgraph AI["🤖 Detection Rules"]
            NLP[Scam Text Classifier<br/>Rules + Keywords]
            URL_ML[URL Phishing Detector<br/>Feature Analysis]
            UPI_ML[UPI Fraud Analyzer<br/>Rules + Anomaly]
        end
        
        subgraph Services["📊 Services"]
            RISK[Phone Lookup Scorer<br/>Rule-based Composite 0-100]
            INTEL[Fraud Intelligence<br/>Heatmap + Trends]
        end
    end

    subgraph DB["🗄️ MongoDB"]
        USERS[(Users)]
        REPORTS[(Fraud Reports)]
        SCANS[(Scan Results)]
        NUMBERS[(Phone Numbers)]
    end

    UI --> API_SVC
    API_SVC -->|REST API| ROUTER
    ROUTER --> AUTH
    ROUTER --> NLP
    ROUTER --> URL_ML
    ROUTER --> UPI_ML
    ROUTER --> RISK
    ROUTER --> INTEL
    NLP --> SCANS
    URL_ML --> SCANS
    UPI_ML --> SCANS
    INTEL --> REPORTS
    INTEL --> NUMBERS
    AUTH --> USERS
```

## Data Flow — Scam Text Analysis

```mermaid
sequenceDiagram
    participant U as User
    participant D as Dashboard
    participant A as FastAPI
    participant M as Scam Classifier
    participant DB as MongoDB

    U->>D: Paste suspicious text
    D->>A: POST /api/scan/text
    A->>M: classify(text)
    M->>M: Extract keywords
    M->>M: Calculate urgency score
    M->>M: Analyze structure
    M->>M: Compute risk score
    M-->>A: TextScanResult
    A->>DB: Save scan result
    A-->>D: JSON response
    D->>D: Render risk gauge + keywords
    D-->>U: Visual analysis result
```

## Data Flow — URL Phishing Detection

```mermaid
sequenceDiagram
    participant U as User
    participant D as Dashboard
    participant A as FastAPI
    participant M as URL Detector
    participant DB as MongoDB

    U->>D: Enter URL
    D->>A: POST /api/scan/url
    A->>M: analyze(url)
    M->>M: Parse URL components
    M->>M: Extract lexical features
    M->>M: Check brand impersonation
    M->>M: Calculate entropy + TLD risk
    M-->>A: URLScanResult
    A->>DB: Save scan result
    A-->>D: JSON response
    D->>D: Render issues + safe alternative
    D-->>U: Phishing analysis
```

## Detection Pipeline

```mermaid
graph LR
    subgraph Input
        TEXT[Raw Text]
        URL_IN[URL String]
        UPI_IN[Transaction Data]
    end

    subgraph Feature_Extraction["Feature Extraction"]
        KW[Keyword Matching<br/>6 categories × 100+ keywords]
        URG[Urgency Scoring<br/>19 pressure patterns]
        STRUCT[Structural Analysis<br/>6 regex patterns]
        LEX[Lexical Features<br/>15+ URL features]
        BRAND[Brand Impersonation<br/>19 Indian brands]
        RULES[Rule Engine<br/>11 UPI fraud patterns]
    end

    subgraph Scoring["Scoring"]
        COMP[Detector risk score<br/>Phone lookup adds community signals]
        RISK_LVL[Risk Level<br/>LOW/MED/HIGH/CRIT]
    end

    subgraph Output
        VERDICT[Verdict + Explanation]
        KEYWORDS[Detected Keywords]
        RECOMMEND[Recommendation]
    end

    TEXT --> KW --> COMP
    TEXT --> URG --> COMP
    TEXT --> STRUCT --> COMP
    URL_IN --> LEX --> COMP
    URL_IN --> BRAND --> COMP
    UPI_IN --> RULES --> COMP
    COMP --> RISK_LVL --> VERDICT
    COMP --> KEYWORDS
    COMP --> RECOMMEND
```

## Database Schema

```mermaid
erDiagram
    USERS {
        ObjectId _id PK
        string email UK
        string password_hash
        string full_name
        string phone
        string role
        datetime created_at
        int total_scans
        int total_reports
    }

    FRAUD_REPORTS {
        ObjectId _id PK
        ObjectId reporter_id FK
        string phone_number
        string scam_type
        string description
        object location
        array evidence_urls
        int verification_count
        object ai_analysis
        string status
        datetime created_at
    }

    SCAN_RESULTS {
        ObjectId _id PK
        ObjectId user_id FK
        string scan_type
        object input_data
        object result
        boolean is_threat
        datetime created_at
    }

    PHONE_NUMBERS {
        ObjectId _id PK
        string number UK
        float risk_score
        int total_reports
        array scam_categories
        datetime first_reported
        datetime last_reported
        array report_ids
    }

    USERS ||--o{ FRAUD_REPORTS : submits
    USERS ||--o{ SCAN_RESULTS : performs
    FRAUD_REPORTS }o--|| PHONE_NUMBERS : aggregates
```
