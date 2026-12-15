"""
FraudShield AI - Risk Scoring Engine

Composite risk scoring service that can combine signals from
multiple AI modules and community data into a unified risk score.
"""

from typing import Dict, List, Optional
from app.models.scan_result import RiskLevel


class RiskScorer:
    """
    Unified risk scoring engine.
    
    Combines AI model outputs with community intelligence
    to produce a composite risk score (0-100).
    """

    @staticmethod
    def calculate_composite_score(
        ai_score: float,
        community_reports: int = 0,
        report_verifications: int = 0,
    ) -> Dict:
        """
        Calculate a composite risk score combining AI and community signals.
        
        Args:
            ai_score: Risk score from AI model (0-100)
            community_reports: Number of community reports
            report_verifications: Number of verification upvotes

        Returns:
            Dictionary with composite score and contributing factors.
        """
        factors = []

        # AI Model Score (weight: 60%)
        ai_weight = 0.60
        factors.append({
            "source": "AI Analysis",
            "score": round(ai_score, 1),
            "weight": ai_weight,
            "contribution": round(ai_score * ai_weight, 1),
        })

        # Community Reports (weight: 25%)
        community_weight = 0.25
        # Normalize: 1 report = 20 pts, 5+ reports = 100 pts
        community_score = min(community_reports * 20, 100)
        factors.append({
            "source": "Community Reports",
            "score": round(community_score, 1),
            "weight": community_weight,
            "contribution": round(community_score * community_weight, 1),
            "details": f"{community_reports} report(s) from community",
        })

        # Verification Score (weight: 15%)
        verification_weight = 0.15
        # Normalize: each verification adds 15 pts, max 100
        verification_score = min(report_verifications * 15, 100)
        factors.append({
            "source": "Community Verification",
            "score": round(verification_score, 1),
            "weight": verification_weight,
            "contribution": round(verification_score * verification_weight, 1),
            "details": f"{report_verifications} verification(s)",
        })

        # Composite score
        composite = sum(f["contribution"] for f in factors)
        composite = round(min(composite, 100), 1)

        # Risk level
        if composite >= 86:
            risk_level = RiskLevel.CRITICAL
        elif composite >= 61:
            risk_level = RiskLevel.HIGH
        elif composite >= 31:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW

        return {
            "composite_score": composite,
            "risk_level": risk_level.value,
            "factors": factors,
        }


# Global instance
risk_scorer = RiskScorer()
