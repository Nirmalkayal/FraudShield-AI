import unittest

from app.ml.scam_text_model import ScamTextClassifier
from app.ml.url_phishing_model import URLPhishingDetector
from app.models.scan_result import RiskLevel


class URLPhishingDetectorTests(unittest.TestCase):
    def setUp(self):
        self.detector = URLPhishingDetector()

    def test_brand_lookalike_domain_is_phishing(self):
        result = self.detector.analyze("https://evil-hdfcbank.com/login")

        self.assertTrue(result.is_phishing)
        self.assertIn(result.risk_level, (RiskLevel.HIGH, RiskLevel.CRITICAL))

    def test_official_domain_as_subdomain_is_phishing(self):
        result = self.detector.analyze("https://onlinesbi.sbi.evil.com")

        self.assertTrue(result.is_phishing)
        self.assertIn(result.risk_level, (RiskLevel.HIGH, RiskLevel.CRITICAL))

    def test_amazon_login_lookalike_is_phishing(self):
        result = self.detector.analyze("https://amazon-login.xyz")

        self.assertTrue(result.is_phishing)
        self.assertIn(result.risk_level, (RiskLevel.HIGH, RiskLevel.CRITICAL))

    def test_official_bank_domain_is_safe(self):
        result = self.detector.analyze("https://onlinesbi.sbi")

        self.assertFalse(result.is_phishing)
        self.assertEqual(result.risk_level, RiskLevel.LOW)

    def test_unbranded_github_domain_is_safe(self):
        result = self.detector.analyze("https://github.com")

        self.assertFalse(result.is_phishing)
        self.assertEqual(result.risk_level, RiskLevel.LOW)

    def test_amazon_com_is_safe(self):
        for url in (
            "https://www.amazon.com",
            "https://amazon.co.uk",
            "https://amazon.de",
            "https://aws.amazon.com",
            "https://amazon.in",
        ):
            with self.subTest(url=url):
                result = self.detector.analyze(url)
                self.assertFalse(result.is_phishing)
                self.assertEqual(result.risk_level, RiskLevel.LOW)

    def test_non_brand_risk_thresholds_are_preserved(self):
        result = self.detector.analyze("http://192.168.1.1")

        self.assertFalse(result.is_phishing)
        self.assertEqual(result.risk_level, RiskLevel.MEDIUM)

    def test_brand_substring_in_registered_domain_is_detected(self):
        result = self.detector.analyze("https://notsbi.co.in")

        self.assertTrue(result.is_phishing)
        self.assertIn(result.risk_level, (RiskLevel.HIGH, RiskLevel.CRITICAL))


class ScamTextClassifierTests(unittest.TestCase):
    def setUp(self):
        self.classifier = ScamTextClassifier()

    def test_train_word_does_not_trigger_trai_keyword(self):
        result = self.classifier.predict("The train is delayed, I will be late.")

        self.assertEqual(result.risk_score, 0)


if __name__ == "__main__":
    unittest.main()
