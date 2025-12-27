import httpx
from typing import Optional, Dict, Any


class APIClient:
    """API client for communicating with the backend server"""

    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        self.timeout = 10.0

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[Any, Any]:
        """Make HTTP request and handle errors"""
        url = f"{self.base_url}{endpoint}"
        try:
            # Disable proxy environment variables for localhost connections
            with httpx.Client(timeout=self.timeout, trust_env=False) as client:
                response = client.request(method=method, url=url, **kwargs)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            try:
                error_detail = e.response.json().get("detail", str(e))
            except:
                error_detail = f"HTTP {e.response.status_code}: {e.response.text or 'No response content'}"
            raise Exception(f"API Error: {error_detail}")
        except httpx.RequestError as e:
            raise Exception(f"Connection Error: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected Error: {str(e)}")

    def register(self, username: str) -> Dict[Any, Any]:
        """Register a new user"""
        return self._make_request(
            "POST",
            "/api/users/register",
            json={"username": username}
        )

    def login(self, token: str) -> Dict[Any, Any]:
        """Login user with token"""
        return self._make_request(
            "POST",
            "/api/users/login",
            json={"token": token}
        )

    def get_user(self, username: str) -> Dict[Any, Any]:
        """Get user information"""
        return self._make_request(
            "GET",
            f"/api/users/{username}"
        )

    def checkin(self, token: str) -> Dict[Any, Any]:
        """User check-in with token"""
        return self._make_request(
            "POST",
            "/api/checkin",
            json={"token": token}
        )

    def get_leaderboard(self, username: Optional[str] = None) -> Dict[Any, Any]:
        """Get leaderboard"""
        params = {"username": username} if username else {}
        return self._make_request(
            "GET",
            "/api/leaderboard",
            params=params
        )

    def get_stats(self) -> Dict[Any, Any]:
        """Get all statistics"""
        return self._make_request(
            "GET",
            "/api/stats"
        )

    def get_recent_checkins(self) -> Dict[Any, Any]:
        """Get recent check-ins count"""
        return self._make_request(
            "GET",
            "/api/stats/recent-checkins"
        )

    def get_today_checkins(self) -> Dict[Any, Any]:
        """Get today's check-ins count"""
        return self._make_request(
            "GET",
            "/api/stats/today-checkins"
        )
