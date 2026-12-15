"""
FraudShield AI - Fraud Report Models

Pydantic schemas for community fraud reports.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ScamType(str, Enum):
    """Categories of fraud/scam types prevalent in India."""
    FINANCIAL_FRAUD = "financial_fraud"
    DIGITAL_ARREST = "digital_arrest"
    KYC_SCAM = "kyc_scam"
    LOTTERY_SCAM = "lottery_scam"
    IMPERSONATION = "impersonation"
    UPI_FRAUD = "upi_fraud"
    PHISHING = "phishing"
    FAKE_APP = "fake_app"
    JOB_SCAM = "job_scam"
    LOAN_SCAM = "loan_scam"
    OTHER = "other"


class ReportStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    DISMISSED = "dismissed"


class Location(BaseModel):
    """Geographic location of the fraud incident."""
    state: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class FraudReportCreate(BaseModel):
    """Schema for creating a new fraud report."""
    phone_number: str = Field(..., min_length=10, max_length=15)
    scam_type: ScamType
    description: str = Field(..., min_length=10, max_length=2000)
    location: Optional[Location] = None
    evidence_urls: Optional[List[str]] = Field(default_factory=list)


class FraudReportResponse(BaseModel):
    """Schema for fraud report response."""
    id: str
    reporter_id: Optional[str] = None
    phone_number: str
    scam_type: ScamType
    description: str
    location: Optional[Location] = None
    evidence_urls: List[str] = Field(default_factory=list)
    verification_count: int = 0
    ai_analysis: Optional[dict] = None
    status: ReportStatus = ReportStatus.PENDING
    created_at: datetime
    updated_at: Optional[datetime] = None


class TrendingScam(BaseModel):
    """Schema for trending scam data."""
    phone_number: str
    report_count: int
    scam_types: List[str]
    risk_score: float
    last_reported: datetime


class FraudHeatmapData(BaseModel):
    """Schema for geographic fraud density."""
    state: str
    report_count: int
    top_scam_type: str
    risk_level: str
