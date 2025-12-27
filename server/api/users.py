from fastapi import APIRouter, HTTPException
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models import UserRegister, UserLogin, UserResponse
from database import create_user, get_user_by_username, get_user_by_token
from utils import validate_username

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("/register")
async def register_user(user: UserRegister):
    """Register a new user"""
    # Validate username
    if not validate_username(user.username):
        raise HTTPException(
            status_code=400,
            detail="Username must be 3-20 characters long and contain only letters, numbers, and underscores"
        )

    # Check if user already exists
    existing_user = get_user_by_username(user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    # Create user
    result = create_user(user.username)
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to create user")

    user_id, token = result

    return {
        "user_id": user_id,
        "username": user.username,
        "token": token,
        "message": "User registered successfully"
    }


@router.post("/login")
async def login_user(user: UserLogin):
    """User login (verify token)"""
    # Check if user exists by token
    existing_user = get_user_by_token(user.token)
    if not existing_user:
        raise HTTPException(status_code=404, detail="Invalid token")

    return {
        "user_id": existing_user["id"],
        "username": existing_user["username"],
        "token": existing_user["token"],
        "total_score": existing_user["total_score"],
        "last_checkin_time": existing_user["last_checkin_time"]
    }


@router.get("/{username}")
async def get_user(username: str):
    """Get user information"""
    user = get_user_by_username(username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "user_id": user["id"],
        "username": user["username"],
        "total_score": user["total_score"],
        "last_checkin_time": user["last_checkin_time"],
        "created_at": user["created_at"]
    }
