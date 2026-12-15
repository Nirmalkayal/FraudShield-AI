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
            .find({}, {"input_data": 1, "scan_type": 1, "is_threat": 1, "created_at": 1, "result.risk_score": 1, "result.risk_level": 1, "result.verdict": 1})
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
                "input_preview": _truncate_input(r.get("input_data", "")),
                "created_at": r.get("created_at", "").isoformat() if r.get("created_at") else None,
            }
            for r in results
        ]
    except Exception:
        # Return demo data
        from datetime import datetime, timezone, timedelta
        now = datetime.now(timezone.utc)
        return [
            {
                "id": f"demo_{i}",
                "scan_type": ["text", "url", "upi", "text", "url"][i % 5],
                "is_threat": i % 3 == 0,
                "risk_score": [85, 12, 67, 94, 23][i % 5],
                "risk_level": ["critical", "low", "high", "critical", "low"][i % 5],
                "verdict": ["scam", "safe", "dangerous", "scam", "safe"][i % 5],
                "input_preview": [
                    "Your bank account will be blocked...",
                    "https://example.com/safe-page",
                    "UPI payment to unknown@paytm",
                    "Digital arrest warrant issued...",
                    "https://onlinesbi.sbi/login",
                ][i % 5],
                "created_at": (now - timedelta(minutes=i * 15)).isoformat(),
            }
            for i in range(min(limit, 5))
        ]


def _truncate_input(input_data) -> str:
    """Truncate input data for preview display."""
    if isinstance(input_data, dict):
        return f"UPI: {input_data.get('recipient', 'unknown')} - ₹{input_data.get('amount', 0)}"
    text = str(input_data)
    return text[:80] + "..." if len(text) > 80 else text
