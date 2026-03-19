"""
API test suite — Restful-Booker
https://restful-booker.herokuapp.com

These tests run independently of the browser. They validate the HTTP layer
directly and are designed to complement the UI suite (fast feedback, CI-friendly).
"""
import pytest
import allure

from api.booker_client import BookerClient
from data.booking_payloads import valid_booking, partial_update_payload


@pytest.fixture(scope="module")
def client() -> BookerClient:
    """Authenticated BookerClient shared across the module."""
    c = BookerClient()
    c.create_token()
    yield c
    c.close()


@pytest.fixture
def created_booking(client: BookerClient) -> dict:
    """Creates a booking and returns its id + payload for use in tests."""
    payload = valid_booking(firstname="TestUser", lastname="AutoCreated")
    response = client.create_booking(payload)
    assert response.status_code == 200
    data = response.json()
    yield {"id": data["bookingid"], "payload": payload}

    # teardown — best-effort delete
    client.delete_booking(data["bookingid"])


# ================================================================== Health
@allure.suite("API")
@allure.feature("Health")
class TestHealth:

    @allure.title("API is up and healthy")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_ping(self, client: BookerClient):
        response = client.health_check()
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"


# ================================================================== Auth
@allure.suite("API")
@allure.feature("Authentication")
class TestAuth:

    @allure.title("Valid credentials return a token")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_valid_auth_returns_token(self):
        c = BookerClient()
        token = c.create_token("admin", "password123")
        c.close()
        assert token, "Token should not be empty"
        assert len(token) > 5

    @allure.title("Invalid credentials do not return a valid token")
    @allure.severity(allure.severity_level.NORMAL)
    def test_invalid_auth_returns_bad_credentials(self):
        c = BookerClient()
        response = c.post("/auth", json={"username": "wrong", "password": "wrong"})
        c.close()
        body = response.json()
        assert "Bad credentials" in body.get("reason", "")


# ================================================================== Bookings — Read
@allure.suite("API")
@allure.feature("Bookings")
class TestBookingRead:

    @allure.title("GET /booking returns a non-empty list of IDs")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_get_all_booking_ids(self, client: BookerClient):
        response = client.get_all_booking_ids()
        assert response.status_code == 200
        ids = response.json()
        assert isinstance(ids, list)
        assert len(ids) > 0, "Expected at least one booking"

    @allure.title("GET /booking/{id} returns correct booking structure")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_get_booking_by_id(self, client: BookerClient, created_booking: dict):
        booking_id = created_booking["id"]
        response = client.get_booking(booking_id)

        assert response.status_code == 200
        body = response.json()

        required_fields = ["firstname", "lastname", "totalprice", "depositpaid", "bookingdates"]
        for field in required_fields:
            assert field in body, f"Missing field: {field}"

    @allure.title("GET /booking with firstname filter returns matching bookings")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.regression
    def test_filter_by_firstname(self, client: BookerClient, created_booking: dict):
        firstname = created_booking["payload"]["firstname"]
        response = client.get_all_booking_ids(filters={"firstname": firstname})
        assert response.status_code == 200
        results = response.json()
        assert any(r["bookingid"] == created_booking["id"] for r in results)


# ================================================================= Bookings — Write
@allure.suite("API")
@allure.feature("Bookings")
class TestBookingWrite:

    @allure.title("POST /booking creates a booking and returns an ID")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_create_booking(self, client: BookerClient):
        payload = valid_booking()
        response = client.create_booking(payload)

        assert response.status_code == 200
        body = response.json()
        assert "bookingid" in body
        assert body["bookingid"] > 0

        # cleanup
        client.delete_booking(body["bookingid"])

    @allure.title("PUT /booking/{id} fully updates a booking")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_full_update_booking(self, client: BookerClient, created_booking: dict):
        booking_id = created_booking["id"]
        updated = valid_booking(firstname="Updated", lastname="Name")

        response = client.update_booking(booking_id, updated)
        assert response.status_code == 200

        body = response.json()
        assert body["firstname"] == "Updated"
        assert body["lastname"] == "Name"

    @allure.title("PATCH /booking/{id} partially updates firstname and lastname")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_partial_update_booking(self, client: BookerClient, created_booking: dict):
        booking_id = created_booking["id"]
        patch = partial_update_payload("Patched", "Lastname")

        response = client.partial_update_booking(booking_id, patch)
        assert response.status_code == 200

        body = response.json()
        assert body["firstname"] == "Patched"

    @allure.title("DELETE /booking/{id} removes the booking")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_delete_booking(self, client: BookerClient):
        payload = valid_booking()
        create_resp = client.create_booking(payload)
        booking_id = create_resp.json()["bookingid"]

        delete_resp = client.delete_booking(booking_id)
        assert delete_resp.status_code == 201, f"Expected 201, got {delete_resp.status_code}"

        get_resp = client.get_booking(booking_id)
        assert get_resp.status_code == 404, "Deleted booking should return 404"
