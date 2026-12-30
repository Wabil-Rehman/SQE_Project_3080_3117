"""API: getting a token (POST /api/tokens) and revoking it (DELETE /api/tokens)."""
import pytest

from tests.support.data_factory import DEFAULT_PASSWORD


class TestTokenEndpoints:

    def test_correct_password_returns_a_token(self, api, make_user):
        make_user("john")
        response = api.post("/api/tokens", auth=("john", DEFAULT_PASSWORD))
        assert response.status_code == 200
        assert len(response.get_json()["token"]) == 32

    @pytest.mark.parametrize("credentials", [
        ("john", "wrong"), ("john", ""), ("ghost", DEFAULT_PASSWORD), None,
    ], ids=["wrong-password", "empty-password", "unknown-user", "none"])
    def test_bad_credentials_are_rejected(self, api, make_user, credentials):
        make_user("john")
        response = api.post("/api/tokens", auth=credentials)
        assert response.status_code == 401
        assert "token" not in response.get_json()

    def test_token_gives_access(self, api, make_user, token_for):
        make_user("john")
        assert api.get("/api/users", headers=token_for("john")).status_code == 200

    def test_revoked_token_stops_working(self, api, make_user, token_for):
        make_user("john")
        token = token_for("john")
        assert api.delete("/api/tokens", headers=token).status_code == 204
        assert api.get("/api/users", headers=token).status_code == 401

    def test_revoking_needs_a_token(self, api):
        assert api.delete("/api/tokens").status_code == 401
