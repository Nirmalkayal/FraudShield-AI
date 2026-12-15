"""
FraudShield AI - Community Intelligence Routes

API endpoints for community-driven fraud reporting,
trending scams, and geographic fraud data.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from datetime import datetime, timezone
from typing import Optional, List
from bson import ObjectId
from app.models.fraud_report import (
    FraudReportCreate, FraudReportResponse, ScamType
)
from app.ml.scam_text_model import scam_classifier
from app.core.database import database
from app.core.security import get_current_user, get_optional_user
from app.services.fraud_intelligence import fraud_intelligence

router = APIRouter(prefix="/api/community", tags=["Community Intelligence"])


@router.post("/report", response_model=FraudReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    report: FraudReportCreate,
    current_user=Depends(get_optional_user),
):
    """Submit a new fraud report to the community."""
    # Auto-analyze the description with AI
    ai_analysis = scam_classifier.predict(report.description)

    report_doc = {
        "reporter_id": current_user["id"] if current_user else None,
        "phone_number": report.phone_number,
        "scam_type": report.scam_type.value,
        "description": report.description,
        "location": report.location.model_dump() if report.location else None,
        "evidence_urls": report.evidence_urls or [],
        "verification_count": 0,
        "ai_analysis": ai_analysis.model_dump(),
        "status": "pending",
        "created_at": datetime.now(timezone.utc),
        "updated_at": None,
    }

    result = await database.fraud_reports.insert_one(report_doc)
    report_id = str(result.inserted_id)

    # Update phone number aggregate
    try:
        await database.phone_numbers.update_one(
            {"number": report.phone_number},
            {
                "$inc": {"total_reports": 1},
                "$addToSet": {"scam_categories": report.scam_type.value},
                "$set": {"last_reported": datetime.now(timezone.utc)},
                "$setOnInsert": {
                    "number": report.phone_number,
                    "first_reported": datetime.now(timezone.utc),
                    "risk_score": ai_analysis.risk_score,
                },
                "$push": {"report_ids": report_id},
            },
            upsert=True,
        )

        # Update user report count
        if current_user:
            await database.users.update_one(
                {"_id": current_user["_id"]},
                {"$inc": {"total_reports": 1}},
            )
    except Exception:
        pass

    report_doc["id"] = report_id
    return FraudReportResponse(**{
        **report_doc,
        "id": report_id,
        "scam_type": report.scam_type,
    })


@router.get("/reports", response_model=List[FraudReportResponse])
async def get_reports(
    scam_type: Optional[ScamType] = None,
    state: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    """Get paginated fraud reports with optional filters."""
    query = {}
    if scam_type:
        query["scam_type"] = scam_type.value
    if state:
        query["location.state"] = state

    skip = (page - 1) * limit

    cursor = database.fraud_reports.find(query).sort("created_at", -1).skip(skip).limit(limit)
    reports = await cursor.to_list(length=limit)

    return [
        FraudReportResponse(
            id=str(r["_id"]),
            **{k: v for k, v in r.items() if k != "_id"},
        )
        for r in reports
    ]


@router.post("/verify/{report_id}")
async def verify_report(
    report_id: str,
    current_user=Depends(get_current_user),
):
    """Upvote/verify a fraud report."""
    try:
        report_object_id = ObjectId(report_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Report not found")

    report = await database.fraud_reports.find_one(
        {"_id": report_object_id},
        {"verification_count": 1, "verified_by": 1},
    )
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    user_id = current_user["id"]
    current_count = report.get("verification_count", 0)
    if user_id in report.get("verified_by", []):
        return {
            "message": "Report already verified",
            "report_id": report_id,
            "verification_count": current_count,
        }

    result = await database.fraud_reports.update_one(
        {"_id": report_object_id, "verified_by": {"$ne": user_id}},
        {
            "$addToSet": {"verified_by": user_id},
            "$inc": {"verification_count": 1},
            "$set": {"updated_at": datetime.now(timezone.utc)},
        },
    )
    if result.modified_count == 0:
        current_report = await database.fraud_reports.find_one(
            {"_id": report_object_id},
            {"verification_count": 1},
        )
        if current_report is None:
            raise HTTPException(status_code=404, detail="Report not found")
        return {
            "message": "Report already verified",
            "report_id": report_id,
            "verification_count": current_report.get("verification_count", 0),
        }

    return {
        "message": "Report verified successfully",
        "report_id": report_id,
        "verification_count": current_count + 1,
    }


@router.get("/trending")
async def get_trending():
    """Get trending scam numbers and patterns."""
    return await fraud_intelligence.get_trending_scams()


@router.get("/heatmap")
async def get_heatmap():
    """Get geographic fraud density data for the India Fraud Map."""
    return await fraud_intelligence.get_heatmap_data()
