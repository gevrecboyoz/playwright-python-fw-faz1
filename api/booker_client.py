"""
Restful-Booker API client — https://restful-booker.herokuapp.com
A publicly available, stateful REST API built for testing.
Covers: auth, CRUD on bookings, health checks.
"""
from requests import Response
from api.base_client import BaseAPIClient
from utils.logger import get_logger

logger = get_logger(__name__)

BASE_URL = "https://restful-booker.herokuapp.com"


class BookerClient(BaseAPIClient):

    def __init__(self):
        super().__init__(base_url=BASE_URL)
        self._token: str | None = None

    # ------------------------------------------------------------------ auth
    def create_token(self, username: str = "admin", password: str = "password123") -> str:
        response = self.post("/auth", json={"username": username, "password": password})
        response.raise_for_status()
        self._token = response.json().get("token")
        self.session.headers.update({"Cookie": f"token={self._token}"})
        logger.info("Auth token obtained")
        return self._token

    # ------------------------------------------------------------ bookings
    def get_all_booking_ids(self, filters: dict | None = None) -> Response:
        return self.get("/booking", params=filters)

    def get_booking(self, booking_id: int) -> Response:
        return self.get(f"/booking/{booking_id}")

    def create_booking(self, payload: dict) -> Response:
        return self.post("/booking", json=payload)

    def update_booking(self, booking_id: int, payload: dict) -> Response:
        return self.put(f"/booking/{booking_id}", json=payload)

    def partial_update_booking(self, booking_id: int, payload: dict) -> Response:
        return self.patch(f"/booking/{booking_id}", json=payload)

    def delete_booking(self, booking_id: int) -> Response:
        return self.delete(f"/booking/{booking_id}")

    # -------------------------------------------------------------- health
    def health_check(self) -> Response:
        return self.get("/ping")
