"""
FraudShield AI - Fraud Intelligence Service

Aggregates community reports to build fraud profiles,
detects trending scams, and provides geographic analysis.
"""

from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional
from app.core.database import database


# State-level fraud data for India (seed data for demo)
INDIA_STATES_SEED_DATA = {
    "Maharashtra": {"report_count": 245, "top_scam_type": "digital_arrest", "risk_level": "critical"},
    "Delhi": {"report_count": 198, "top_scam_type": "kyc_scam", "risk_level": "critical"},
    "Karnataka": {"report_count": 167, "top_scam_type": "financial_fraud", "risk_level": "high"},
    "Tamil Nadu": {"report_count": 143, "top_scam_type": "impersonation", "risk_level": "high"},
    "Uttar Pradesh": {"report_count": 189, "top_scam_type": "lottery_scam", "risk_level": "critical"},
    "Telangana": {"report_count": 134, "top_scam_type": "upi_fraud", "risk_level": "high"},
    "West Bengal": {"report_count": 112, "top_scam_type": "job_scam", "risk_level": "high"},
    "Rajasthan": {"report_count": 98, "top_scam_type": "financial_fraud", "risk_level": "medium"},
    "Gujarat": {"report_count": 121, "top_scam_type": "kyc_scam", "risk_level": "high"},
    "Madhya Pradesh": {"report_count": 87, "top_scam_type": "lottery_scam", "risk_level": "medium"},
    "Kerala": {"report_count": 76, "top_scam_type": "phishing", "risk_level": "medium"},
    "Punjab": {"report_count": 89, "top_scam_type": "digital_arrest", "risk_level": "medium"},
    "Haryana": {"report_count": 93, "top_scam_type": "financial_fraud", "risk_level": "medium"},
    "Bihar": {"report_count": 67, "top_scam_type": "lottery_scam", "risk_level": "medium"},
    "Andhra Pradesh": {"report_count": 104, "top_scam_type": "upi_fraud", "risk_level": "high"},
    "Odisha": {"report_count": 54, "top_scam_type": "job_scam", "risk_level": "low"},
    "Jharkhand": {"report_count": 61, "top_scam_type": "financial_fraud", "risk_level": "medium"},
    "Assam": {"report_count": 43, "top_scam_type": "impersonation", "risk_level": "low"},
    "Chhattisgarh": {"report_count": 38, "top_scam_type": "lottery_scam", "risk_level": "low"},
    "Uttarakhand": {"report_count": 45, "top_scam_type": "kyc_scam", "risk_level": "low"},
    "Goa": {"report_count": 29, "top_scam_type": "phishing", "risk_level": "low"},
    "Himachal Pradesh": {"report_count": 31, "top_scam_type": "financial_fraud", "risk_level": "low"},
    "Jammu and Kashmir": {"report_count": 27, "top_scam_type": "impersonation", "risk_level": "low"},
    "Tripura": {"report_count": 18, "top_scam_type": "job_scam", "risk_level": "low"},
    "Meghalaya": {"report_count": 15, "top_scam_type": "phishing", "risk_level": "low"},
    "Manipur": {"report_count": 12, "top_scam_type": "lottery_scam", "risk_level": "low"},
    "Nagaland": {"report_count": 10, "top_scam_type": "impersonation", "risk_level": "low"},
    "Arunachal Pradesh": {"report_count": 8, "top_scam_type": "financial_fraud", "risk_level": "low"},
    "Mizoram": {"report_count": 7, "top_scam_type": "phishing", "risk_level": "low"},
    "Sikkim": {"report_count": 5, "top_scam_type": "lottery_scam", "risk_level": "low"},
}


class FraudIntelligenceService:
    """Service for aggregating and analyzing fraud intelligence."""

    async def get_heatmap_data(self) -> List[Dict]:
        """Get state-wise fraud density data for the India map."""
        # Try to get real data from database first
        try:
            pipeline = [
                {"$match": {"location.state": {"$ne": None}}},
                {"$group": {
                    "_id": "$location.state",
                    "report_count": {"$sum": 1},
                    "scam_types": {"$push": "$scam_type"},
                }},
                {"$sort": {"report_count": -1}},
            ]
            cursor = database.fraud_reports.aggregate(pipeline)
            db_data = await cursor.to_list(length=100)

            if db_data and len(db_data) >= 5:
                result = []
                for item in db_data:
                    # Find most common scam type
                    types = item["scam_types"]
                    top_type = max(set(types), key=types.count) if types else "other"
                    count = item["report_count"]
                    risk_level = (
                        "critical" if count > 150
                        else "high" if count > 100
                        else "medium" if count > 50
                        else "low"
                    )
                    result.append({
                        "state": item["_id"],
                        "report_count": count,
                        "top_scam_type": top_type,
                        "risk_level": risk_level,
                    })
                return result
        except Exception:
            pass

        # Fall back to seed data for demo
        return [
            {"state": state, **data}
            for state, data in INDIA_STATES_SEED_DATA.items()
        ]

    async def get_trending_scams(self, limit: int = 10) -> List[Dict]:
        """Get trending scam numbers based on recent reports."""
        try:
            week_ago = datetime.now(timezone.utc) - timedelta(days=7)
            pipeline = [
                {"$match": {"created_at": {"$gte": week_ago}}},
                {"$group": {
                    "_id": "$phone_number",
                    "report_count": {"$sum": 1},
                    "scam_types": {"$addToSet": "$scam_type"},
                    "last_reported": {"$max": "$created_at"},
                }},
                {"$sort": {"report_count": -1}},
                {"$limit": limit},
            ]
            cursor = database.fraud_reports.aggregate(pipeline)
            results = await cursor.to_list(length=limit)

            return [
                {
                    "phone_number": r["_id"],
                    "report_count": r["report_count"],
                    "scam_types": r["scam_types"],
                    "risk_score": min(r["report_count"] * 20, 100),
                    "last_reported": r["last_reported"].isoformat(),
                }
                for r in results
            ]
        except Exception:
            # Return demo data
            return [
                {
                    "phone_number": "+91-98765-43210",
                    "report_count": 47,
                    "scam_types": ["digital_arrest", "impersonation"],
                    "risk_score": 94,
                    "last_reported": datetime.now(timezone.utc).isoformat(),
                },
                {
                    "phone_number": "+91-87654-32109",
                    "report_count": 31,
                    "scam_types": ["kyc_scam", "financial_fraud"],
                    "risk_score": 88,
                    "last_reported": datetime.now(timezone.utc).isoformat(),
                },
                {
                    "phone_number": "+91-76543-21098",
                    "report_count": 28,
                    "scam_types": ["lottery_scam"],
                    "risk_score": 82,
                    "last_reported": datetime.now(timezone.utc).isoformat(),
                },
                {
                    "phone_number": "+91-65432-10987",
                    "report_count": 19,
                    "scam_types": ["upi_fraud"],
                    "risk_score": 76,
                    "last_reported": datetime.now(timezone.utc).isoformat(),
                },
                {
                    "phone_number": "+91-54321-09876",
                    "report_count": 14,
                    "scam_types": ["job_scam", "phishing"],
                    "risk_score": 68,
                    "last_reported": datetime.now(timezone.utc).isoformat(),
                },
            ]

    async def get_dashboard_stats(self) -> Dict:
        """Get aggregate dashboard statistics."""
        try:
            total_scans = await database.scan_results.count_documents({})
            threats_blocked = await database.scan_results.count_documents({"is_threat": True})
            total_reports = await database.fraud_reports.count_documents({})
            total_users = await database.users.count_documents({})
            states_protected = len(await database.fraud_reports.distinct(
                "location.state",
                {"location.state": {"$nin": [None, ""]}},
            ))

            # Recent threat rate
            today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0)
            today_scans = await database.scan_results.count_documents(
                {"created_at": {"$gte": today}}
            )
            today_threats = await database.scan_results.count_documents(
                {"created_at": {"$gte": today}, "is_threat": True}
            )

            return {
                "total_scans": total_scans,
                "threats_blocked": threats_blocked,
                "community_reports": total_reports,
                "active_users": total_users,
                "today_scans": today_scans,
                "today_threats": today_threats,
                "states_protected": states_protected,
                "threat_rate": round(threats_blocked / total_scans * 100, 1) if total_scans else 0.0,
                "source": "database",
            }
        except Exception:
            # Preserve the statistics shape while indicating unavailable data.
            return {
                "total_scans": 0,
                "threats_blocked": 0,
                "community_reports": 0,
                "active_users": 0,
                "today_scans": 0,
                "today_threats": 0,
                "states_protected": 0,
                "threat_rate": 0.0,
                "source": "unavailable",
            }


# Global instance
fraud_intelligence = FraudIntelligenceService()
