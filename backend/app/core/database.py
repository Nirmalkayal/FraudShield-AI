"""
FraudShield AI - Database Connection

Async MongoDB connection using Motor (async driver for PyMongo).
Manages connection lifecycle and provides collection accessors.
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import settings
from typing import Optional


class Database:
    """Async MongoDB connection manager."""

    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None

    async def connect(self):
        """Establish connection to MongoDB."""
        self.client = AsyncIOMotorClient(settings.MONGODB_URI)
        self.db = self.client[settings.MONGODB_DB_NAME]

        # Create indexes
        await self._create_indexes()

        print(f"✅ Connected to MongoDB: {settings.MONGODB_DB_NAME}")

    async def disconnect(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            print("🔌 Disconnected from MongoDB")

    async def _create_indexes(self):
        """Create database indexes for optimal query performance."""
        if self.db is None:
            raise RuntimeError("Database connection is not initialized. Call connect() first.")

        # Phone numbers - unique index for fast lookups
        await self.db.phone_numbers.create_index("number", unique=True, sparse=True)

        # Fraud reports - compound index for trend analysis
        await self.db.fraud_reports.create_index([
            ("scam_type", 1),
            ("created_at", -1)
        ])
        await self.db.fraud_reports.create_index("phone_number")

        # Scan results - time series index
        await self.db.scan_results.create_index([("created_at", -1)])
        await self.db.scan_results.create_index("user_id")

        # Users - unique email
        await self.db.users.create_index("email", unique=True)

    # --- Collection accessors ---

    @property
    def users(self):
        if self.db is None:
            raise RuntimeError("Database connection is not initialized.")
        return self.db.users

    @property
    def fraud_reports(self):
        if self.db is None:
            raise RuntimeError("Database connection is not initialized.")
        return self.db.fraud_reports

    @property
    def scan_results(self):
        if self.db is None:
            raise RuntimeError("Database connection is not initialized.")
        return self.db.scan_results

    @property
    def phone_numbers(self):
        if self.db is None:
            raise RuntimeError("Database connection is not initialized.")
        return self.db.phone_numbers


# Global database instance
database = Database()
