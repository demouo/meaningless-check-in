from fastapi import APIRouter, HTTPException
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models import CheckinRequest, CheckinResponse
from database import get_user_by_token, check_today_checkin, create_checkin, get_user_by_id
from utils import get_next_day_start_utc8

router = APIRouter(prefix="/api", tags=["checkin"])


@router.post("/checkin")
async def checkin(request: CheckinRequest):
    """User check-in"""
    # Check if user exists by token
    user = get_user_by_token(request.token)
    if not user:
        raise HTTPException(status_code=404, detail="Invalid token")

    user_id = user["id"]

    # Check if user has already checked in today
    if check_today_checkin(user_id):
        next_checkin = get_next_day_start_utc8()
        return CheckinResponse(
            success=False,
            message="You have already checked in today",
            next_checkin_available=next_checkin
        )

    # Create check-in record
    score_earned = 10
    checkin_id = create_checkin(user_id, score_earned)

    if checkin_id is None:
        raise HTTPException(status_code=500, detail="Failed to create check-in")

    # Get updated user info
    updated_user = get_user_by_id(user_id)

    return CheckinResponse(
        success=True,
        score_earned=score_earned,
        total_score=updated_user["total_score"],
        checkin_time=datetime.utcnow(),
        message="Check-in successful!"
    )
