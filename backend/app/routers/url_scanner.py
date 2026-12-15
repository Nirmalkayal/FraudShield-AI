"""
FraudShield AI - URL Scanner Routes

API endpoints for analyzing URLs for phishing indicators.
"""

from fastapi import APIRouter, Depends
from datetime import datetime, timezone
from app.models.scan_result import URLScanRequest, URLScanResult, RiskLevel
from app.ml.url_phishing_model import url_detector
from app.core.database import database
from app.core.security import get_optional_user

router = APIRouter(prefix="/api/scan", tags=["URL Scanner"])


@router.post("/url", response_model=URLScanResult)
async def scan_url(
    request: URLScanRequest,
    current_user=Depends(get_optional_user),
):
    """
    Analyze a URL for phishing indicators.
    
    Checks for brand impersonation, suspicious TLDs, domain entropy,
    structural anomalies, and more. Returns detailed analysis with
    safe alternatives when brand spoofing is detected.
    """
    # Run URL analysis
    result = url_detector.analyze(request.url)

    # Save scan result
    try:
        scan_doc = {
            "user_id": current_user["id"] if current_user else None,
            "scan_type": "url",
            "input_data": request.url,
            "result": result.model_dump(),
            "is_threat": result.is_phishing,
            "created_at": datetime.now(timezone.utc),
        }
        await database.scan_results.insert_one(scan_doc)

        if current_user:
            await database.users.update_one(
                {"_id": current_user["_id"]},
                {"$inc": {"total_scans": 1}},
            )
    except Exception:
        pass

    return result
