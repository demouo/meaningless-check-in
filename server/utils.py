from datetime import datetime, timedelta
import re


def get_utc8_now() -> datetime:
    """Get current time in UTC+8 timezone"""
    return datetime.utcnow() + timedelta(hours=8)


def get_today_start_utc8() -> datetime:
    """Get today's start time (00:00:00) in UTC+8"""
    now_utc8 = get_utc8_now()
    return now_utc8.replace(hour=0, minute=0, second=0, microsecond=0)


def get_next_day_start_utc8() -> datetime:
    """Get next day's start time (00:00:00) in UTC+8"""
    return get_today_start_utc8() + timedelta(days=1)


def validate_username(username: str) -> bool:
    """Validate username format (3-20 chars, alphanumeric and underscore only)"""
    if not username or len(username) < 3 or len(username) > 20:
        return False
    return bool(re.match(r'^[a-zA-Z0-9_]+$', username))


def format_datetime(dt: datetime) -> str:
    """Format datetime to string"""
    if dt is None:
        return "Never"
    return dt.strftime("%Y-%m-%d %H:%M:%S")
