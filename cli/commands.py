from api_client import APIClient
from display import (
    display_success, display_error, display_info,
    display_checkin_result, display_user_info,
    display_leaderboard, display_stats
)
import os
import json

# Session file to store current user token
SESSION_FILE = os.path.join(os.path.dirname(__file__), ".session")


class CommandHandler:
    """Handle CLI commands"""

    def __init__(self, base_url: str = "http://localhost:8001"):
        self.client = APIClient(base_url)
        self.current_token, self.current_username = self.load_session()

    def load_session(self) -> tuple:
        """Load current user token and username from session file"""
        if os.path.exists(SESSION_FILE):
            try:
                with open(SESSION_FILE, 'r') as f:
                    data = json.load(f)
                    return (data.get('token', ''), data.get('username', ''))
            except:
                return ('', '')
        return ('', '')

    def save_session(self, token: str, username: str = ''):
        """Save current user token to session file"""
        with open(SESSION_FILE, 'w') as f:
            json.dump({'token': token, 'username': username}, f)
        self.current_token = token
        self.current_username = username

    def clear_session(self):
        """Clear session file"""
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
        self.current_token = ''
        self.current_username = ''

    def cmd_register(self, username: str):
        """Register a new user"""
        try:
            result = self.client.register(username)
            token = result.get('token')
            display_success(f"User '{username}' registered successfully!")
            display_info(f"User ID: {result.get('user_id')}")
            display_info(f"Your token: {token}")
            display_info("Please save this token securely!")
            # Auto save token after registration
            self.save_session(token, username)
            display_info(f"Token saved locally. You are now logged in.")
        except Exception as e:
            display_error(str(e))

    def cmd_login(self, token: str):
        """Login user with token"""
        try:
            result = self.client.login(token)
            username = result.get('username')
            self.save_session(token, username)
            display_success(f"Logged in as '{username}'")
            display_info(f"Total Score: {result.get('total_score', 0)}")
        except Exception as e:
            display_error(str(e))

    def cmd_check(self):
        """Check-in"""
        if not self.current_token:
            display_error("Please login first")
            return

        try:
            result = self.client.checkin(self.current_token)
            display_checkin_result(result)

            # Show recent activity if check-in was successful
            if result.get('success'):
                try:
                    stats = self.client.get_stats()
                    recent_count = stats.get('recent_checkins', {}).get('count', 0)
                    display_info(f"\nRecent activity: {recent_count} people checked in during the last minute")
                except:
                    pass
        except Exception as e:
            display_error(str(e))

    def cmd_me(self):
        """Show current user information"""
        if not self.current_username:
            display_error("Please login first")
            return

        try:
            user = self.client.get_user(self.current_username)
            display_user_info(user)
        except Exception as e:
            display_error(str(e))

    def cmd_rank(self):
        """Show leaderboard"""
        try:
            leaderboard = self.client.get_leaderboard(self.current_username if self.current_username else None)
            display_leaderboard(leaderboard)
        except Exception as e:
            display_error(str(e))

    def cmd_stats(self):
        """Show statistics"""
        try:
            stats = self.client.get_stats()
            display_stats(stats)
        except Exception as e:
            display_error(str(e))
