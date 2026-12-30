"""API: creating a user (POST /api/users)."""
import pytest

from tests.support.known_bug import known_bug

VALID = {"username": "newbie", "email": "newbie@example.com", "password": "secret"}

crashes = known_bug("BUG-07", "the API crashes on values of the wrong type")
accepted = known_bug("BUG-08", "the API accepts data the web forms refuse")


class TestCreateUserEndpoint:

    def test_valid_data_creates_a_user_who_can_log_in(self, api):
        response = api.post("/api/users", json=VALID)
        assert response.status_code == 201
        assert response.headers["Location"].endswith(f"/api/users/{response.get_json()['id']}")
        assert api.post("/api/tokens", auth=("newbie", "secret")).status_code == 200

    @pytest.mark.parametrize("field", ["username", "email", "password"])
    def test_missing_field_is_rejected(self, api, field):
        data = {key: value for key, value in VALID.items() if key != field}
        response = api.post("/api/users", json=data)
        assert response.status_code == 400
        assert response.get_json()["message"] == (
            "must include username, email and password fields")

    @pytest.mark.parametrize("taken, message", [
        ({"username": "newbie"}, "please use a different username"),
        ({"email": "newbie@example.com"}, "please use a different email address"),
    ], ids=["username", "email"])
    def test_taken_value_is_rejected(self, api, taken, message):
        api.post("/api/users", json=VALID)
        other = {"username": "other", "email": "other@example.com", "password": "x"}
        response = api.post("/api/users", json={**other, **taken})
        assert response.status_code == 400
        assert response.get_json()["message"] == message

    @pytest.mark.parametrize("body, content_type, status", [
        ("{broken", "application/json", 400), ("username=newbie", "text/plain", 415),
    ], ids=["broken-json", "not-json"])
    def test_unreadable_body_is_rejected(self, api, body, content_type, status):
        response = api.post("/api/users", data=body, content_type=content_type)
        assert response.status_code == status

    @pytest.mark.parametrize("wrong", [
        pytest.param({"password": 123}, marks=crashes),
        pytest.param({"username": None}, marks=crashes),
        pytest.param({"email": "not-an-email"}, marks=accepted),
        pytest.param({"username": ""}, marks=accepted),
    ], ids=["number-as-password", "null-username", "invalid-email", "empty-username"])
    def test_invalid_value_is_rejected(self, api, wrong):
        assert api.post("/api/users", json={**VALID, **wrong}).status_code == 400
