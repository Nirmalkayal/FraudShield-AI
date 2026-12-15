import unittest
from types import SimpleNamespace

from bson import ObjectId
from fastapi import HTTPException

from app.core.database import database
from app.core.security import get_current_user
from app.routers.community import verify_report


class FakeFraudReports:
    def __init__(self, report_id):
        self.report_id = ObjectId(report_id)
        self.document = {"verification_count": 0, "verified_by": []}

    async def find_one(self, query, projection=None):
        if query.get("_id") != self.report_id:
            return None
        if projection is None:
            return self.document.copy()
        return {key: self.document[key] for key in projection if key in self.document}

    async def update_one(self, query, update):
        user_id = query["verified_by"]["$ne"]
        if user_id in self.document["verified_by"]:
            return SimpleNamespace(modified_count=0)
        self.document["verified_by"].append(user_id)
        self.document["verification_count"] += update["$inc"]["verification_count"]
        return SimpleNamespace(modified_count=1)


class ReportVerificationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.report_id = str(ObjectId())
        self.previous_db = database.db
        self.collection = FakeFraudReports(self.report_id)
        database.db = SimpleNamespace(fraud_reports=self.collection)

    async def asyncTearDown(self):
        database.db = self.previous_db

    async def test_same_user_verifies_once(self):
        user = {"id": "user-123"}

        first = await verify_report(self.report_id, user)
        second = await verify_report(self.report_id, user)

        self.assertEqual(first["verification_count"], 1)
        self.assertEqual(second["verification_count"], 1)
        self.assertEqual(self.collection.document["verification_count"], 1)

    async def test_missing_credentials_are_unauthorized(self):
        with self.assertRaises(HTTPException) as context:
            await get_current_user(None)

        self.assertEqual(context.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
