"""
FraudShield AI - UPI Fraud Detection Routes

API endpoints for analyzing UPI transactions for fraud indicators.
"""

from fastapi import APIRouter, Depends
from datetime import datetime, timezone
from app.models.scan_result import UPITransactionRequest, UPIScanResult, RiskLevel
from app.ml.anomaly_detector import upi_detector
from app.core.database import database
from app.core.security import get_optional_user

router = APIRouter(prefix="/api/scan", tags=["UPI Fraud Detection"])


@router.post("/upi", response_model=UPIScanResult)
async def scan_upi(
    request: UPITransactionRequest,
    current_user=Depends(get_optional_user),
):
    """
    Analyze a UPI transaction for fraud indicators.
    
    Checks for QR code scams, fake refund patterns, suspicious
    recipient handles, amount anomalies, and timing-based risks.
    """
    # Run UPI analysis
    result = upi_detector.analyze(
        recipient_upi=request.recipient_upi,
        amount=request.amount,
        context=request.context,
        is_new_recipient=request.is_new_recipient,
        time_of_day=request.time_of_day,
    )

    # Save scan result
    try:
        scan_doc = {
            "user_id": current_user["id"] if current_user else None,
            "scan_type": "upi",
            "input_data": {
                "recipient": request.recipient_upi,
                "amount": request.amount,
                "context": request.context,
            },
            "result": result.model_dump(),
            "is_threat": result.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL),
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
