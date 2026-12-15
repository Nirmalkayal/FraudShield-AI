"""
FraudShield AI - Authentication Routes

Handles user registration, login, and profile retrieval.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timezone
from bson import ObjectId
from app.models.user import UserRegister, UserLogin, UserProfile, TokenResponse, UserRole
from app.core.database import database
from app.core.security import (
    hash_password, verify_password, create_access_token, get_current_user
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    """Register a new user account."""
    # Check if email already exists
    existing = await database.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create user document
    user_doc = {
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "full_name": user_data.full_name,
        "phone": user_data.phone,
        "role": "user",
        "created_at": datetime.now(timezone.utc),
        "total_scans": 0,
        "total_reports": 0,
    }

    result = await database.users.insert_one(user_doc)
    user_id = str(result.inserted_id)

    # Generate JWT token
    token = create_access_token(data={"sub": user_id})

    return TokenResponse(
        access_token=token,
        user=UserProfile(
            id=user_id,
            email=user_data.email,
            full_name=user_data.full_name,
            phone=user_data.phone,
            role=UserRole.USER,
            created_at=user_doc["created_at"],
        ),
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Authenticate and get JWT token."""
    user = await database.users.find_one({"email": credentials.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    user_id = str(user["_id"])
    token = create_access_token(data={"sub": user_id})

    return TokenResponse(
        access_token=token,
        user=UserProfile(
            id=user_id,
            email=user["email"],
            full_name=user["full_name"],
            phone=user.get("phone"),
            role=user.get("role", "user"),
            created_at=user["created_at"],
            total_scans=user.get("total_scans", 0),
            total_reports=user.get("total_reports", 0),
        ),
    )


@router.get("/me", response_model=UserProfile)
async def get_profile(current_user=Depends(get_current_user)):
    """Get current user profile."""
    return UserProfile(
        id=current_user["id"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        phone=current_user.get("phone"),
        role=current_user.get("role", "user"),
        created_at=current_user["created_at"],
        total_scans=current_user.get("total_scans", 0),
        total_reports=current_user.get("total_reports", 0),
    )
