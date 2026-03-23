"""
Cloudbeds API Client
Handles OAuth2 authentication and provides methods for common API endpoints.

Usage:
    from cloudbeds_api import CloudbedsAPI
    api = CloudbedsAPI()
    properties = api.get_properties()
"""

import os
import sys
import time
import threading
from collections import deque

import requests
from dotenv import load_dotenv

load_dotenv()

# Cloudbeds rate limit: max 4 API calls per second.
# Enforced globally across all CloudbedsAPI instances.
MAX_CALLS_PER_SECOND = 4


class _RateLimiter:
    """Thread-safe sliding-window rate limiter."""

    def __init__(self, max_calls, period=1.0):
        self._max_calls = max_calls
        self._period = period
        self._timestamps = deque()
        self._lock = threading.Lock()

    def wait(self):
        with self._lock:
            now = time.monotonic()
            # Remove timestamps older than the window
            while self._timestamps and now - self._timestamps[0] >= self._period:
                self._timestamps.popleft()
            if len(self._timestamps) >= self._max_calls:
                sleep_until = self._timestamps[0] + self._period
                sleep_time = sleep_until - now
                if sleep_time > 0:
                    time.sleep(sleep_time)
            self._timestamps.append(time.monotonic())


_rate_limiter = _RateLimiter(MAX_CALLS_PER_SECOND)


class CloudbedsAPI:
    def __init__(self):
        cb_host = os.getenv("CLOUDBEDS_HOST", "hotels.cloudbeds.com")
        self.base_url = os.getenv("CLOUDBEDS_API_BASE_URL", f"https://{cb_host}/api/v1.2/")
        self._cb_host = cb_host
        self.access_token = os.getenv("CLOUDBEDS_ACCESS_TOKEN")
        self.api_key = os.getenv("CLOUDBEDS_API_KEY")
        self.refresh_token = os.getenv("CLOUDBEDS_REFRESH_TOKEN")
        self.client_id = os.getenv("CLOUDBEDS_CLIENT_ID")
        self.client_secret = os.getenv("CLOUDBEDS_CLIENT_SECRET")

        self._env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
        self._token_url = f"https://{cb_host}/api/v1.2/access_token"

        # Use access_token if available, otherwise fall back to API key
        self.token = self.access_token or self.api_key
        if not self.token:
            print("Error: No authentication configured.")
            print("Set CLOUDBEDS_ACCESS_TOKEN or CLOUDBEDS_API_KEY in .env")
            sys.exit(1)

    def _headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    def _refresh_access_token(self):
        """Use the refresh token to get a new access token and save it to .env."""
        if not self.refresh_token or not self.client_id or not self.client_secret:
            return False
        try:
            response = requests.post(self._token_url, data={
                "grant_type": "refresh_token",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "refresh_token": self.refresh_token,
            })
            if response.status_code != 200:
                return False
            data = response.json()
            self.token = data["access_token"]
            self.access_token = data["access_token"]
            if data.get("refresh_token"):
                self.refresh_token = data["refresh_token"]
            # Save to .env so future runs don't need to refresh
            try:
                from dotenv import set_key
                env_path = os.path.abspath(self._env_path)
                set_key(env_path, "CLOUDBEDS_ACCESS_TOKEN", self.token)
                if data.get("refresh_token"):
                    set_key(env_path, "CLOUDBEDS_REFRESH_TOKEN", self.refresh_token)
            except Exception:
                pass  # Non-fatal — token still works in memory
            return True
        except Exception:
            return False

    def _request(self, method, url, **kwargs):
        """Make a request with auto-refresh on 401."""
        response = method(url, headers=self._headers(), **kwargs)
        if response.status_code == 401 and self._refresh_access_token():
            response = method(url, headers=self._headers(), **kwargs)
        response.raise_for_status()
        return response.json()

    def _get(self, endpoint, params=None):
        """Make authenticated GET request to the Cloudbeds API."""
        _rate_limiter.wait()
        url = f"{self.base_url.rstrip('/')}/{endpoint}"
        return self._request(requests.get, url, params=params)

    def _post(self, endpoint, data=None):
        """Make authenticated POST request to the Cloudbeds API."""
        _rate_limiter.wait()
        url = f"{self.base_url.rstrip('/')}/{endpoint}"
        return self._request(requests.post, url, data=data)

    def get_properties(self):
        """Get all properties (hotels) accessible with current credentials."""
        return self._get("getHotels")

    def get_reservations(self, property_id, **kwargs):
        """Get reservations for a property."""
        params = {"propertyID": property_id, **kwargs}
        return self._get("getReservations", params)

    def get_guests(self, property_id, **kwargs):
        """Get guests for a property."""
        params = {"propertyID": property_id, **kwargs}
        return self._get("getGuests", params)

    def get_rooms(self, property_id):
        """Get rooms for a property."""
        return self._get("getRooms", params={"propertyID": property_id})

    def get_reservation(self, reservation_id, property_id):
        """Get a single reservation by ID."""
        return self._get("getReservation", params={
            "reservationID": reservation_id,
            "propertyID": property_id,
        })

    def get_guest(self, guest_id, property_id):
        """Get a single guest by ID."""
        return self._get("getGuest", params={
            "guestID": guest_id,
            "propertyID": property_id,
        })

    def get_housekeeping(self, property_id):
        """Get housekeeping status for all rooms."""
        return self._get("getHousekeepingStatus", params={
            "propertyID": property_id,
        })

    def get_rate_plans(self, property_id, start_date, end_date):
        """Get rate plans with availability for a date range."""
        return self._get("getRatePlans", params={
            "propertyID": property_id,
            "startDate": start_date,
            "endDate": end_date,
        })

    def post_reservation_note(self, reservation_id, note, property_id):
        """Add a note to a reservation."""
        return self._post("postReservationNote", data={
            "reservationID": reservation_id,
            "propertyID": property_id,
            "note": note,
        })
