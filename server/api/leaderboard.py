from fastapi import APIRouter, Query
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models import LeaderboardResponse, RankEntry
from database import get_leaderboard, get_user_by_username, get_user_rank, get_users_around_rank

router = APIRouter(prefix="/api", tags=["leaderboard"])


@router.get("/leaderboard")
async def get_leaderboard_data(username: Optional[str] = Query(None)):
    """Get leaderboard with top 50 and user's surrounding ranks"""
    # Get top 50 users
    top_users = get_leaderboard(50)
    top_50 = []

    for idx, user in enumerate(top_users):
        top_50.append(RankEntry(
            rank=idx + 1,
            username=user["username"],
            total_score=user["total_score"],
            last_checkin_time=user["last_checkin_time"]
        ))

    current_user = None
    around_user = []

    # If username is provided, get user's rank and surrounding users
    if username:
        user = get_user_by_username(username)
        if user:
            user_rank = get_user_rank(user["id"])

            if user_rank:
                current_user = RankEntry(
                    rank=user_rank,
                    username=user["username"],
                    total_score=user["total_score"],
                    last_checkin_time=user["last_checkin_time"]
                )

                # Get users around current user's rank (if not in top 50)
                if user_rank > 50:
                    around_users = get_users_around_rank(user_rank, 5)
                    for idx, u in enumerate(around_users):
                        rank = user_rank - 5 + idx
                        if rank > 0:
                            around_user.append(RankEntry(
                                rank=rank,
                                username=u["username"],
                                total_score=u["total_score"],
                                last_checkin_time=u["last_checkin_time"]
                            ))

    return LeaderboardResponse(
        top_50=top_50,
        current_user=current_user,
        around_user=around_user
    )
