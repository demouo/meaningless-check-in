import sqlite3
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from contextlib import contextmanager
import os
import uuid


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "checkin.db")


@contextmanager
def get_db_connection():
    """Get database connection context manager"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database():
    """Initialize database tables and indexes"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                token TEXT UNIQUE NOT NULL,
                total_score INTEGER DEFAULT 0,
                last_checkin_time TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add token column if it doesn't exist (for existing databases)
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN token TEXT UNIQUE")
        except sqlite3.OperationalError:
            pass  # Column already exists

        # Create checkins table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                checkin_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                score_earned INTEGER DEFAULT 10,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_score
            ON users(total_score DESC)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_checkins_time
            ON checkins(checkin_time DESC)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_checkins_user
            ON checkins(user_id)
        """)


# User operations
def create_user(username: str) -> Optional[Tuple[int, str]]:
    """Create a new user and return (user_id, token)"""
    try:
        token = str(uuid.uuid4())
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, token, total_score) VALUES (?, ?, ?)",
                (username, token, 0)
            )
            return (cursor.lastrowid, token)
    except sqlite3.IntegrityError:
        return None


def get_user_by_username(username: str) -> Optional[dict]:
    """Get user by username"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None


def get_user_by_id(user_id: int) -> Optional[dict]:
    """Get user by user_id"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None


def get_user_by_token(token: str) -> Optional[dict]:
    """Get user by token"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE token = ?",
            (token,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None


# Check-in operations
def check_today_checkin(user_id: int) -> bool:
    """Check if user has checked in today (UTC+8 timezone)"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Get today's date in UTC+8
        now_utc8 = datetime.utcnow() + timedelta(hours=8)
        today_start = now_utc8.replace(hour=0, minute=0, second=0, microsecond=0)
        today_start_utc = today_start - timedelta(hours=8)

        cursor.execute("""
            SELECT COUNT(*) as count FROM checkins
            WHERE user_id = ? AND checkin_time >= ?
        """, (user_id, today_start_utc.isoformat()))

        result = cursor.fetchone()
        return result['count'] > 0


def create_checkin(user_id: int, score: int = 10) -> Optional[int]:
    """Create a check-in record and update user score"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Create checkin record
        cursor.execute("""
            INSERT INTO checkins (user_id, score_earned)
            VALUES (?, ?)
        """, (user_id, score))

        checkin_id = cursor.lastrowid

        # Update user's total score and last checkin time
        cursor.execute("""
            UPDATE users
            SET total_score = total_score + ?,
                last_checkin_time = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (score, user_id))

        return checkin_id


# Leaderboard operations
def get_leaderboard(limit: int = 50) -> List[dict]:
    """Get top N users by score"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, username, total_score, last_checkin_time
            FROM users
            ORDER BY total_score DESC, last_checkin_time DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]


def get_user_rank(user_id: int) -> Optional[int]:
    """Get user's rank by score"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) + 1 as rank
            FROM users
            WHERE total_score > (
                SELECT total_score FROM users WHERE id = ?
            )
        """, (user_id,))
        result = cursor.fetchone()
        return result['rank'] if result else None


def get_users_around_rank(rank: int, range_size: int = 5) -> List[dict]:
    """Get users around a specific rank"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        offset = max(0, rank - range_size - 1)
        limit = range_size * 2 + 1

        cursor.execute("""
            SELECT id, username, total_score, last_checkin_time
            FROM users
            ORDER BY total_score DESC, last_checkin_time DESC
            LIMIT ? OFFSET ?
        """, (limit, offset))
        return [dict(row) for row in cursor.fetchall()]


# Statistics operations
def get_recent_checkins_count(seconds: int = 60) -> int:
    """Get count of check-ins in the last N seconds"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        time_threshold = datetime.utcnow() - timedelta(seconds=seconds)

        cursor.execute("""
            SELECT COUNT(*) as count
            FROM checkins
            WHERE checkin_time >= ?
        """, (time_threshold.isoformat(),))

        result = cursor.fetchone()
        return result['count'] if result else 0


def get_today_checkins_count() -> int:
    """Get count of check-ins today (UTC+8 timezone)"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Get today's date in UTC+8
        now_utc8 = datetime.utcnow() + timedelta(hours=8)
        today_start = now_utc8.replace(hour=0, minute=0, second=0, microsecond=0)
        today_start_utc = today_start - timedelta(hours=8)

        cursor.execute("""
            SELECT COUNT(*) as count
            FROM checkins
            WHERE checkin_time >= ?
        """, (today_start_utc.isoformat(),))

        result = cursor.fetchone()
        return result['count'] if result else 0

