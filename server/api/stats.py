from fastapi import APIRouter
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models import RecentCheckinsResponse, TodayCheckinsResponse, StatsResponse
from database import get_recent_checkins_count, get_today_checkins_count
from utils import get_utc8_now

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/recent-checkins")
async def get_recent_checkins():
    """Get count of check-ins in the last 1 minute"""
    count = get_recent_checkins_count(60)
    return RecentCheckinsResponse(
        count=count,
        time_window="60 seconds",
        timestamp=datetime.utcnow()
    )


@router.get("/today-checkins")
async def get_today_checkins():
    """Get count of check-ins today (UTC+8 timezone)"""
    count = get_today_checkins_count()
    now_utc8 = get_utc8_now()
    return TodayCheckinsResponse(
        count=count,
        date=now_utc8.strftime("%Y-%m-%d"),
        timezone="UTC+8"
    )


@router.get("")
async def get_all_stats():
    """Get all statistics (combined endpoint)"""
    recent_count = get_recent_checkins_count(60)
    today_count = get_today_checkins_count()
    now_utc8 = get_utc8_now()

    return StatsResponse(
        recent_checkins={
            "count": recent_count,
            "time_window": "60 seconds"
        },
        today_checkins={
            "count": today_count,
            "date": now_utc8.strftime("%Y-%m-%d")
        },
        timestamp=datetime.utcnow()
    )
