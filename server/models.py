from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# User related models
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, pattern=r'^[a-zA-Z0-9_]+$')


class UserLogin(BaseModel):
    token: str


class UserResponse(BaseModel):
    user_id: int
    username: str
    total_score: int
    last_checkin_time: Optional[datetime]
    created_at: datetime


# Check-in related models
class CheckinRequest(BaseModel):
    token: str


class CheckinResponse(BaseModel):
    success: bool
    score_earned: Optional[int] = None
    total_score: Optional[int] = None
    checkin_time: Optional[datetime] = None
    message: str
    next_checkin_available: Optional[datetime] = None


# Leaderboard related models
class RankEntry(BaseModel):
    rank: int
    username: str
    total_score: int
    last_checkin_time: Optional[datetime]


class LeaderboardResponse(BaseModel):
    top_50: List[RankEntry]
    current_user: Optional[RankEntry] = None
    around_user: List[RankEntry] = []


# Statistics related models
class RecentCheckinsResponse(BaseModel):
    count: int
    time_window: str = "60 seconds"
    timestamp: datetime


class TodayCheckinsResponse(BaseModel):
    count: int
    date: str
    timezone: str = "UTC+8"


class StatsResponse(BaseModel):
    recent_checkins: dict
    today_checkins: dict
    timestamp: datetime
