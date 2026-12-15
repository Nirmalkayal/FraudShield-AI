"""
FraudShield AI - Scam Detection Routes

API endpoints for analyzing text messages, call transcripts,
and SMS for scam patterns.
"""

from fastapi import APIRouter, Depends
from datetime import datetime, timezone
from app.models.scan_result import TextScanRequest, TextScanResult, NumberLookupRequest, NumberLookupResult, RiskLevel
from app.ml.scam_text_model import scam_classifier
from app.services.risk_scorer import risk_scorer
from app.core.database import database
from app.core.security import get_optional_user

router = APIRouter(prefix="/api/scan", tags=["Scam Detection"])


@router.post("/text", response_model=TextScanResult)
async def scan_text(
    request: TextScanRequest,
    current_user=Depends(get_optional_user),
):
    """
    Analyze text for scam patterns.
    
    Accepts SMS messages, call transcripts, WhatsApp messages, etc.
    Returns a detailed risk analysis with scam category, confidence,
    detected keywords, and recommendations.
    """
    # Run AI analysis
    result = scam_classifier.predict(request.text)

    # Save scan result to database
    try:
        scan_doc = {
            "user_id": current_user["id"] if current_user else None,
            "scan_type": "text",
            "input_data": request.text[:500],  # Truncate for storage
            "result": result.model_dump(),
            "is_threat": result.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL),
            "created_at": datetime.now(timezone.utc),
        }
        await database.scan_results.insert_one(scan_doc)

        # Update user scan count
        if current_user:
            await database.users.update_one(
                {"_id": current_user["_id"]},
                {"$inc": {"total_scans": 1}},
            )
    except Exception:
        pass  # Don't fail the API if DB write fails

    return result


@router.post("/number", response_model=NumberLookupResult)
async def lookup_number(request: NumberLookupRequest):
    """
    Look up a phone number's risk profile.
    
    Returns aggregated intelligence from community reports
    and AI analysis.
    """
    phone = request.phone_number

    try:
        # Check phone_numbers collection
        number_doc = await database.phone_numbers.find_one({"number": phone})

        if number_doc:
            return NumberLookupResult(
                phone_number=phone,
                risk_score=number_doc.get("risk_score", 0),
                risk_level=number_doc.get("risk_level", "low"),
                total_reports=number_doc.get("total_reports", 0),
                scam_categories=number_doc.get("scam_categories", []),
                first_reported=number_doc.get("first_reported"),
                last_reported=number_doc.get("last_reported"),
                community_verdict="reported" if number_doc.get("total_reports", 0) > 0 else "unknown",
            )

        # Check fraud_reports for this number
        report_count = await database.fraud_reports.count_documents({"phone_number": phone})

        if report_count > 0:
            # Aggregate report types
            pipeline = [
                {"$match": {"phone_number": phone}},
                {"$group": {
                    "_id": None,
                    "scam_types": {"$addToSet": "$scam_type"},
                    "first": {"$min": "$created_at"},
                    "last": {"$max": "$created_at"},
                    "verifications": {"$sum": "$verification_count"},
                }},
            ]
            cursor = database.fraud_reports.aggregate(pipeline)
            agg = await cursor.to_list(length=1)

            if agg:
                data = agg[0]
                composite = risk_scorer.calculate_composite_score(
                    ai_score=50, community_reports=report_count,
                    report_verifications=data.get("verifications", 0),
                )
                return NumberLookupResult(
                    phone_number=phone,
                    risk_score=composite["composite_score"],
                    risk_level=composite["risk_level"],
                    total_reports=report_count,
                    scam_categories=data.get("scam_types", []),
                    first_reported=data.get("first"),
                    last_reported=data.get("last"),
                    community_verdict="reported",
                )
    except Exception:
        pass

    # No data found
    return NumberLookupResult(
        phone_number=phone,
        risk_score=0,
        risk_level=RiskLevel.LOW,
        total_reports=0,
        community_verdict="unknown",
    )
