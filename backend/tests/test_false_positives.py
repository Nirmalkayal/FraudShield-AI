import unittest

from app.ml.scam_text_model import scam_classifier
from app.models.scan_result import RiskLevel


LEGITIMATE_MESSAGES = {
    "bank OTP": "Your OTP for a transaction of Rs 2,499 is 483920. Do not share it with anyone, not even bank staff.",
    "delivery notice": "Your parcel is out for delivery today between 2pm and 6pm. Track it in the app.",
    "government advisory": "As part of Cyber Swachhta Pakhwada, CERT-In advises you to keep your devices bot free. Get the bot removal tool at https://www.csk.in",
    "salary credit": "Your salary of Rs 45,000 has been credited to your account ending 4321.",
    "personal text": "Hi, are we meeting at 5pm tomorrow? I will bring the notes.",
    "UPI payment confirmation": "Rs 500 paid to coffeehouse@okhdfcbank. UPI reference 1234567890.",
    "bank KYC reminder": "Dear customer, please complete your pending KYC at your home branch to avoid service interruption.",
    "electricity bill": "Your electricity bill of Rs 1,240 is due on 20 December. Pay online to avoid disconnection.",
}


class FalsePositiveSweepTests(unittest.TestCase):
    def assert_message_stays_below_medium(self, label):
        result = scam_classifier.predict(LEGITIMATE_MESSAGES[label])

        self.assertLess(result.risk_score, 31.0)
        self.assertEqual(result.risk_level, RiskLevel.LOW)

    def test_bank_otp(self):
        self.assert_message_stays_below_medium("bank OTP")

    def test_delivery_notice(self):
        self.assert_message_stays_below_medium("delivery notice")

    def test_government_advisory(self):
        self.assert_message_stays_below_medium("government advisory")

    def test_salary_credit(self):
        self.assert_message_stays_below_medium("salary credit")

    def test_personal_text(self):
        self.assert_message_stays_below_medium("personal text")

    def test_upi_payment_confirmation(self):
        self.assert_message_stays_below_medium("UPI payment confirmation")

    def test_bank_kyc_reminder(self):
        self.assert_message_stays_below_medium("bank KYC reminder")

    def test_electricity_bill(self):
        self.assert_message_stays_below_medium("electricity bill")


if __name__ == "__main__":
    unittest.main()
