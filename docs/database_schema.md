# FraudShield AI — Database Schema Documentation

## Overview

FraudShield uses **MongoDB** as its primary database, chosen for:
- Flexible schema for heterogeneous fraud report formats
- Embedded documents for denormalized read patterns
- Report aggregation for state-level heatmap queries
- Time-series friendly for scan history

## Collections

### 1. `users`

Stores registered user accounts.

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Primary key |
| `email` | string | Unique email address |
| `password_hash` | string | bcrypt hashed password |
| `full_name` | string | User's display name |
| `phone` | string | Optional phone number |
| `role` | string | `user` or `admin` |
| `created_at` | datetime | Registration timestamp |
| `total_scans` | int | Count of scans performed |
| `total_reports` | int | Count of fraud reports submitted |

**Indexes:**
- `email` — unique index

---

### 2. `fraud_reports`

Community-submitted fraud reports. Each report is analyzed by the rule-based detectors.

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Primary key |
| `reporter_id` | string | User ID (nullable for anonymous) |
| `phone_number` | string | The reported scam number |
| `scam_type` | string | Enum: `digital_arrest`, `kyc_scam`, `financial_fraud`, `lottery_scam`, `impersonation`, `upi_fraud`, `phishing`, `fake_app`, `job_scam`, `loan_scam`, `other` |
| `description` | string | Free-text description of the scam |
| `location` | object | `{ state, city, latitude, longitude }` |
| `evidence_urls` | array | Screenshots or proof links |
| `verification_count` | int | Community upvotes/confirmations |
| `ai_analysis` | object | Embedded AI prediction result |
| `status` | string | `pending`, `verified`, `dismissed` |
| `created_at` | datetime | Report timestamp |
| `updated_at` | datetime | Last modification time |

**Indexes:**
- `phone_number` — for aggregation queries
- `(scam_type, created_at)` — compound for trend analysis

---

### 3. `scan_results`

History of all scans performed (text, URL, UPI).

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Primary key |
| `user_id` | string | User ID (nullable for anonymous) |
| `scan_type` | string | `text`, `url`, `upi`, `number` |
| `input_data` | mixed | The text/URL/transaction analyzed |
| `result` | object | Full AI analysis result (embedded) |
| `is_threat` | boolean | Whether this was flagged as a threat |
| `created_at` | datetime | Scan timestamp |

**Indexes:**
- `created_at` — descending for time-series queries
- `user_id` — for per-user history

---

### 4. `phone_numbers`

Aggregated intelligence per phone number, updated when reports are submitted.

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Primary key |
| `number` | string | Phone number (unique) |
| `risk_score` | float | Detector score captured when the number is first added from a report |
| `total_reports` | int | Number of community reports |
| `scam_categories` | array | List of reported scam types |
| `first_reported` | datetime | First report timestamp |
| `last_reported` | datetime | Most recent report |
| `report_ids` | array | References to fraud_reports |

**Indexes:**
- `number` — unique index for fast lookups

## Query Patterns

### Common queries (using available indexes where applicable):

1. **Scan text/URL/UPI** → Write to `scan_results` (insert)
2. **Phone number lookup** → Read from `phone_numbers` by `number` (indexed)
3. **Trending scams** → Aggregate `fraud_reports` by `phone_number` in last 7 days
4. **Fraud heatmap** → Aggregate `fraud_reports` by `location.state`
5. **Dashboard stats** → Count `scan_results` and `fraud_reports`
6. **Recent activity** → Read `scan_results` sorted by `created_at` desc

The public `/api/dashboard/recent` response omits `input_data`, so scanned text is not included in the dashboard feed. The database still stores `input_data` for scan records.
