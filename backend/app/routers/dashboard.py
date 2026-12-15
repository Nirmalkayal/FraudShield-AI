"""
FraudShield AI - Dashboard Routes

API endpoints for dashboard statistics and recent activity.
"""

from fastapi import APIRouter
from typing import List, Dict
from app.services.fraud_intelligence import fraud_intelligence
from app.core.database import database

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
async def get_stats():
    """
    Get aggregate dashboard statistics.
    
    Returns total scans, threats blocked, community reports,
    active users, and today's activity.
    """
    return await fraud_intelligence.get_dashboard_stats()


@router.get("/recent")
async def get_recent_activity(limit: int = 10):
    """Get recent scan activity for the dashboard feed."""
    try:
        cursor = (
            database.scan_results
            .find({}, {"scan_type": 1, "is_threat": 1, "created_at": 1, "result.risk_score": 1, "result.risk_level": 1, "result.verdict": 1})
            .sort("created_at", -1)
            .limit(limit)
        )
        results = await cursor.to_list(length=limit)

        return [
            {
                "id": str(r["_id"]),
                "scan_type": r.get("scan_type", "unknown"),
                "is_threat": r.get("is_threat", False),
                "risk_score": r.get("result", {}).get("risk_score", 0),
                "risk_level": r.get("result", {}).get("risk_level", "low"),
                "verdict": r.get("result", {}).get("verdict", "safe"),
                "created_at": r.get("created_at", "").isoformat() if r.get("created_at") else None,
            }
            for r in results
        ]
    except Exception:
        return []
