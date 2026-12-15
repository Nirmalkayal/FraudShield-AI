"""
FraudShield AI - Scan Result Models

Pydantic schemas for all types of scan results (text, URL, UPI).
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class ScanType(str, Enum):
    TEXT = "text"
    URL = "url"
    UPI = "upi"
    NUMBER = "number"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Verdict(str, Enum):
    SAFE = "safe"
    SUSPICIOUS = "suspicious"
    DANGEROUS = "dangerous"
    SCAM = "scam"


# --- Text Scan ---

class TextScanRequest(BaseModel):
    """Schema for scam text analysis request."""
    text: str = Field(..., min_length=5, max_length=5000,
                      description="Text to analyze (SMS, call transcript, message)")


class DetectedKeyword(BaseModel):
    """A scam keyword detected in the text."""
    keyword: str
    category: str
    severity: str  # low, medium, high


class TextScanResult(BaseModel):
    """Schema for scam text analysis result."""
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    verdict: Verdict
    scam_category: Optional[str] = None
    confidence: float = Field(..., ge=0, le=1)
    detected_keywords: List[DetectedKeyword] = Field(default_factory=list)
    explanation: str = ""
    recommendation: str = ""


# --- URL Scan ---

class URLScanRequest(BaseModel):
    """Schema for URL phishing analysis request."""
    url: str = Field(..., min_length=5, max_length=2000)


class URLIssue(BaseModel):
    """A specific issue found with the URL."""
    issue: str
    severity: str  # low, medium, high, critical
    detail: str


class URLScanResult(BaseModel):
    """Schema for URL phishing analysis result."""
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    verdict: Verdict
    is_phishing: bool
    confidence: float = Field(..., ge=0, le=1)
    issues_found: List[URLIssue] = Field(default_factory=list)
    domain_info: Dict[str, str] = Field(default_factory=dict)
    safe_alternative: Optional[str] = None
    explanation: str = ""


# --- UPI Scan ---

class UPITransactionRequest(BaseModel):
    """Schema for UPI transaction fraud check."""
    recipient_upi: str = Field(..., description="Recipient UPI ID (e.g. someone@paytm)")
    amount: float = Field(..., gt=0, description="Transaction amount in INR")
    context: Optional[str] = Field(None, description="Context of transaction (e.g. 'Scan QR to receive refund')")
    is_new_recipient: bool = Field(False, description="Whether this is a first-time recipient")
    time_of_day: Optional[str] = Field(None, description="Time of transaction (HH:MM)")


class UPIWarning(BaseModel):
    """A specific UPI fraud warning."""
    warning: str
    severity: str
    detail: str


class UPIScanResult(BaseModel):
    """Schema for UPI fraud analysis result."""
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    verdict: Verdict
    warnings: List[UPIWarning] = Field(default_factory=list)
    anomaly_detected: bool = False
    recommendation: str = ""


# --- Phone Number Lookup ---

class NumberLookupRequest(BaseModel):
    """Schema for phone number risk lookup."""
    phone_number: str = Field(..., min_length=10, max_length=15)


class NumberLookupResult(BaseModel):
    """Schema for phone number risk profile."""
    phone_number: str
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    total_reports: int = 0
    scam_categories: List[str] = Field(default_factory=list)
    first_reported: Optional[datetime] = None
    last_reported: Optional[datetime] = None
    community_verdict: str = "unknown"


# --- Generic Scan Response ---

class ScanResultResponse(BaseModel):
    """Unified scan result wrapper."""
    id: Optional[str] = None
    scan_type: ScanType
    input_summary: str
    result: Dict
    is_threat: bool
    created_at: datetime
