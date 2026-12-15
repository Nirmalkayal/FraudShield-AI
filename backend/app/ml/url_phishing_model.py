"""
FraudShield AI - URL Phishing Detection Model

Analyzes URLs for phishing indicators using lexical feature extraction
and pattern matching. Checks against known Indian banking brand patterns
and common phishing techniques.

For production, this would use a trained Random Forest model on the
PhiUSIIL dataset. The MVP uses a feature-based scoring system that
mirrors what the ML model would learn.
"""

import re
import math
from urllib.parse import urlparse, parse_qs
from typing import List, Dict, Optional, Tuple
from app.models.scan_result import (
    URLScanResult, URLIssue, RiskLevel, Verdict
)


def _registrable_domain(host: str) -> str:
    """Return the registrable portion of a hostname using the supported suffixes."""
    normalized = host.lower()
    if normalized.startswith("www."):
        normalized = normalized[4:]
    labels = normalized.split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in {
        "co.in", "net.in", "org.in", "gov.in", "ac.in", "nic.in", "co.uk"
    }:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:]) if len(labels) >= 2 else normalized


def _is_official(host: str, official_domains: List[str]) -> bool:
    """Match only an official host or a subdomain of an official host."""
    normalized = host.lower()
    return any(
        normalized == official.lower() or normalized.endswith("." + official.lower())
        for official in official_domains
    )


class URLPhishingDetector:
    """
    Phishing URL detector using lexical feature analysis.
    
    Extracts 15+ features from URLs without visiting them,
    including entropy, brand similarity, TLD analysis, and
    structural anomalies.
    """

    def __init__(self):
        """Initialize with Indian brand database and suspicious patterns."""

        # Official domains for major Indian services
        self.trusted_domains: Dict[str, List[str]] = {
            "SBI": ["onlinesbi.sbi", "sbi.co.in", "sbiyono.sbi"],
            "HDFC": ["hdfcbank.com", "hdfcsec.com"],
            "ICICI": ["icicibank.com", "icicidirect.com"],
            "Axis": ["axisbank.com"],
            "Kotak": ["kotak.com", "kotaksecurities.com"],
            "PNB": ["pnbindia.in", "netpnb.com"],
            "BOB": ["bankofbaroda.in"],
            "Canara": ["canarabank.com"],
            "Paytm": ["paytm.com"],
            "PhonePe": ["phonepe.com"],
            "GPay": ["pay.google.com"],
            "Amazon": ["amazon.in", "amazon.com", "amazon.co.uk", "amazon.de"],
            "Flipkart": ["flipkart.com"],
            "RBI": ["rbi.org.in"],
            "EPFO": ["epfindia.gov.in"],
            "Income Tax": ["incometax.gov.in", "incometaxindiaefiling.gov.in"],
            "Aadhaar": ["uidai.gov.in"],
            "DigiLocker": ["digilocker.gov.in"],
            "IRCTC": ["irctc.co.in"],
        }

        # Brand keywords that phishers commonly mimic
        self.brand_keywords = [
            "sbi", "hdfc", "icici", "axis", "kotak", "pnb", "canara",
            "paytm", "phonepe", "gpay", "googlepay", "bhim",
            "amazon", "flipkart", "myntra", "swiggy", "zomato",
            "rbi", "aadhaar", "uidai", "pan", "epfo", "irctc",
            "jio", "airtel", "vi", "bsnl",
        ]

        # Suspicious TLDs commonly used in phishing
        self.suspicious_tlds = {
            ".xyz", ".icu", ".top", ".tk", ".ml", ".ga", ".cf", ".gq",
            ".buzz", ".club", ".online", ".site", ".store", ".live",
            ".info", ".work", ".click", ".link", ".rest", ".fit",
        }

        # Legitimate Indian TLDs
        self.trusted_tlds = {
            ".gov.in", ".nic.in", ".ac.in", ".co.in", ".org.in",
            ".in", ".com", ".org", ".net", ".edu",
        }

        self._loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def _calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of a string (higher = more random)."""
        if not text:
            return 0.0
        prob = {c: text.count(c) / len(text) for c in set(text)}
        return -sum(p * math.log2(p) for p in prob.values())

    def _extract_features(self, url: str) -> Dict[str, any]:
        """Extract all lexical features from a URL."""
        try:
            parsed = urlparse(url if "://" in url else f"http://{url}")
        except Exception:
            return {"parse_error": True}

        domain = parsed.netloc or parsed.path.split("/")[0]
        path = parsed.path or ""
        query = parsed.query or ""

        # Remove port if present
        domain_clean = domain.split(":")[0].lower()

        features = {
            "url_length": len(url),
            "domain": domain_clean,
            "registrable_domain": _registrable_domain(domain_clean),
            "path": path,
            "has_https": parsed.scheme == "https",
            "domain_length": len(domain_clean),
            "path_length": len(path),
            "num_dots": domain_clean.count("."),
            "num_hyphens": domain_clean.count("-"),
            "num_underscores": url.count("_"),
            "num_slashes": path.count("/"),
            "num_params": len(parse_qs(query)),
            "has_at_sign": "@" in url,
            "has_ip_address": bool(re.match(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", domain_clean)),
            "digit_ratio": sum(c.isdigit() for c in domain_clean) / max(len(domain_clean), 1),
            "special_char_count": sum(1 for c in url if c in "!@#$%^&*()+={}[]|\\<>"),
            "domain_entropy": self._calculate_entropy(domain_clean),
            "has_suspicious_tld": any(domain_clean.endswith(tld) for tld in self.suspicious_tlds),
            "subdomain_count": max(domain_clean.count(".") - 1, 0),
        }

        return features

    def _check_brand_impersonation(self, features: Dict[str, any]) -> List[Tuple[str, str]]:
        """
        Check if the domain is impersonating a known brand.
        Returns list of (brand, issue_description).
        """
        issues = []
        domain_lower = features["domain"].lower()
        first_label = features["registrable_domain"].split(".")[0]

        for brand, official_domains in self.trusted_domains.items():
            # Check if domain contains the brand keyword
            brand_keyword = brand.lower()
            if brand_keyword in domain_lower and first_label != brand_keyword:
                # But is NOT the official domain
                if not _is_official(domain_lower, official_domains):
                    issues.append((
                        brand,
                        f'Domain contains "{brand}" but is NOT the official {brand} website. '
                        f"Official domains: {', '.join(official_domains)}"
                    ))

        return issues

    def _find_safe_alternative(self, domain: str) -> Optional[str]:
        """Find the official domain if this looks like a brand impersonation."""
        domain_lower = domain.lower()
        for brand, official_domains in self.trusted_domains.items():
            if brand.lower() in domain_lower:
                return f"https://{official_domains[0]}"
        return None

    def analyze(self, url: str) -> URLScanResult:
        """
        Analyze a URL for phishing indicators.
        
        Returns a detailed report including risk score, identified issues,
        and safe alternatives if brand impersonation is detected.
        """
        features = self._extract_features(url)

        if features.get("parse_error"):
            return URLScanResult(
                risk_score=50.0,
                risk_level=RiskLevel.MEDIUM,
                verdict=Verdict.SUSPICIOUS,
                is_phishing=False,
                confidence=0.3,
                issues_found=[URLIssue(
                    issue="Invalid URL format",
                    severity="medium",
                    detail="The URL could not be parsed properly."
                )],
                explanation="The URL format is invalid or malformed.",
            )

        domain = features["domain"]
        issues: List[URLIssue] = []
        risk_points = 0.0

        # --- Check 1: Brand impersonation (highest priority) ---
        brand_issues = self._check_brand_impersonation(features)
        for brand, description in brand_issues:
            issues.append(URLIssue(
                issue=f"Possible {brand} impersonation",
                severity="critical",
                detail=description,
            ))
            risk_points += 35

        # --- Check 2: IP address instead of domain ---
        if features["has_ip_address"]:
            issues.append(URLIssue(
                issue="IP address used instead of domain name",
                severity="high",
                detail="Legitimate websites use domain names, not raw IP addresses.",
            ))
            risk_points += 25

        # --- Check 3: Suspicious TLD ---
        if features["has_suspicious_tld"]:
            issues.append(URLIssue(
                issue="Suspicious top-level domain",
                severity="high",
                detail=f"The domain uses a TLD commonly associated with phishing sites.",
            ))
            risk_points += 20

        # --- Check 4: No HTTPS ---
        if not features["has_https"]:
            issues.append(URLIssue(
                issue="No HTTPS encryption",
                severity="medium",
                detail="The site does not use HTTPS. Legitimate banking/payment sites always use HTTPS.",
            ))
            risk_points += 10

        # --- Check 5: Excessive URL length ---
        if features["url_length"] > 100:
            issues.append(URLIssue(
                issue="Unusually long URL",
                severity="medium",
                detail=f"URL length ({features['url_length']} chars) is suspicious. "
                       "Phishing URLs are often excessively long to hide malicious content.",
            ))
            risk_points += 10

        # --- Check 6: High domain entropy ---
        if features["domain_entropy"] > 4.0:
            issues.append(URLIssue(
                issue="High domain randomness",
                severity="medium",
                detail=f"Domain entropy ({features['domain_entropy']:.2f}) suggests a randomly generated domain.",
            ))
            risk_points += 15

        # --- Check 7: @ sign in URL ---
        if features["has_at_sign"]:
            issues.append(URLIssue(
                issue="@ sign in URL",
                severity="high",
                detail="The @ sign in URLs can redirect to a different domain than displayed.",
            ))
            risk_points += 20

        # --- Check 8: Excessive subdomains ---
        if features["subdomain_count"] >= 3:
            issues.append(URLIssue(
                issue="Excessive subdomains",
                severity="medium",
                detail=f"Domain has {features['subdomain_count']} subdomains, which is unusual for legitimate sites.",
            ))
            risk_points += 12

        # --- Check 9: Many hyphens in domain ---
        if features["num_hyphens"] >= 3:
            issues.append(URLIssue(
                issue="Excessive hyphens in domain",
                severity="medium",
                detail="Multiple hyphens in domain names are common in phishing URLs.",
            ))
            risk_points += 10

        # --- Check 10: High digit ratio in domain ---
        if features["digit_ratio"] > 0.3:
            issues.append(URLIssue(
                issue="High digit ratio in domain",
                severity="low",
                detail="The domain contains an unusually high proportion of numbers.",
            ))
            risk_points += 8

        # --- Check 11: Trusted domain verification ---
        is_known_trusted = False
        for brand, official_domains in self.trusted_domains.items():
            if _is_official(features["registrable_domain"], official_domains):
                is_known_trusted = True
                break

        if is_known_trusted:
            risk_points = max(risk_points - 50, 0)

        # Calculate final risk score (0-100)
        risk_score = round(min(risk_points, 100), 1)
        has_brand_impersonation = bool(brand_issues)
        if has_brand_impersonation:
            risk_score = max(risk_score, 60.0)

        # Determine risk level and verdict
        if risk_score >= 70:
            risk_level = RiskLevel.CRITICAL
            verdict = Verdict.SCAM
            is_phishing = True
        elif risk_score >= 45:
            risk_level = RiskLevel.HIGH
            verdict = Verdict.DANGEROUS
            is_phishing = True
        elif risk_score >= 25:
            risk_level = RiskLevel.MEDIUM
            verdict = Verdict.SUSPICIOUS
            is_phishing = False
        else:
            risk_level = RiskLevel.LOW
            verdict = Verdict.SAFE
            is_phishing = False

        if has_brand_impersonation:
            is_phishing = True

        # Confidence based on number and severity of issues found
        confidence = min(0.3 + (len(issues) * 0.12), 0.98)

        # Domain info
        domain_info = {
            "domain": domain,
            "has_https": str(features["has_https"]),
            "entropy": f"{features['domain_entropy']:.2f}",
            "subdomain_count": str(features["subdomain_count"]),
        }

        # Safe alternative
        safe_alternative = self._find_safe_alternative(domain) if is_phishing else None

        # Explanation
        if is_phishing:
            critical_issues = [i for i in issues if i.severity in ("critical", "high")]
            explanation = (
                f"🚨 This URL is likely a phishing site. "
                f"Found {len(issues)} issue(s), including {len(critical_issues)} critical/high severity. "
                f"Do NOT enter any personal information on this site."
            )
        elif risk_level == RiskLevel.MEDIUM:
            explanation = (
                f"⚡ This URL has some suspicious characteristics. "
                f"Exercise caution before entering sensitive information."
            )
        else:
            explanation = "✅ This URL appears to be legitimate. No significant phishing indicators were found."

        return URLScanResult(
            risk_score=risk_score,
            risk_level=risk_level,
            verdict=verdict,
            is_phishing=is_phishing,
            confidence=round(confidence, 3),
            issues_found=issues,
            domain_info=domain_info,
            safe_alternative=safe_alternative,
            explanation=explanation,
        )


# Global detector instance
url_detector = URLPhishingDetector()
