"""Route-level tests using Flask's test client (no browser needed).

These check server-side behaviour that is hard to reach through the UI,
such as the open-redirect protection on the `next` parameter.
"""
import pytest

from app.models import User
from tests.support.known_bug import known_bug


class TestAuthRoutes:

    def test_login_page_loads(self, client):
        response = client.get("/auth/login")
        assert response.status_code == 200
        assert b"Sign In" in response.data

    def test_successful_login_redirects_to_home(self, client, make_user):
        make_user("john")
        response = client.login("john")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/index")

    def test_wrong_password_shows_error(self, client, make_user):
        make_user("john")
        response = client.post("/auth/login", follow_redirects=True,
                               data={"username": "john", "password": "wrong"})
        assert b"Invalid username or password" in response.data

    def test_unknown_user_shows_error(self, client):
        response = client.post("/auth/login", follow_redirects=True,
                               data={"username": "ghost", "password": "x"})
        assert b"Invalid username or password" in response.data

    def test_login_respects_safe_next_parameter(self, client, make_user):
        make_user("john")
        response = client.login("john", next_url="/explore")
        assert response.headers["Location"].endswith("/explore")

    @pytest.mark.parametrize("next_url", [
        "http://evil.example.com/",
        "//evil.example.com/",
        pytest.param("http:///evil.example.com/", marks=known_bug(
            "BUG-03", "login can redirect to another site")),
        pytest.param("https:evil.example.com", marks=known_bug(
            "BUG-03", "login can redirect to another site")),
    ], ids=["full-address", "no-scheme", "three-slashes", "no-slashes"])
    def test_login_ignores_external_next_parameter(self, client, make_user, next_url):
        make_user("john")
        response = client.login("john", next_url=next_url)
        assert response.headers["Location"].endswith("/index")

    def test_protected_page_redirects_anonymous_user(self, client):
        response = client.get("/index")
        assert response.status_code == 302
        assert "/auth/login?next=" in response.headers["Location"]

    @pytest.mark.parametrize("path", [
        "/auth/login", "/auth/register", "/auth/reset_password_request",
        "/auth/reset_password/any-token",
    ], ids=["login", "register", "request-reset", "reset"])
    def test_logged_in_user_is_sent_home(self, client, logged_in_user, path):
        response = client.get(path)
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/index")

    def test_register_creates_user(self, client, db):
        response = client.post("/auth/register", follow_redirects=True, data={
            "username": "newbie", "email": "newbie@example.com",
            "password": "pw", "password2": "pw"})
        assert b"Congratulations, you are now a registered user!" in response.data
        assert db.session.scalar(db.select(User).filter_by(username="newbie"))

    def test_logout_ends_session(self, client, make_user):
        make_user("john")
        client.login("john")
        client.get("/auth/logout")
        assert client.get("/index").status_code == 302

    def test_reset_password_with_valid_token(self, client, make_user):
        token = make_user("john").get_reset_password_token()
        response = client.post(f"/auth/reset_password/{token}", follow_redirects=True,
                               data={"password": "brand-new", "password2": "brand-new"})
        assert b"Your password has been reset." in response.data
        assert client.login("john", "brand-new").headers["Location"].endswith("/index")

    def test_reset_password_with_invalid_token_redirects_home(self, client):
        response = client.get("/auth/reset_password/bad-token")
        assert response.status_code == 302

    def test_unknown_user_profile_returns_404(self, client, make_user):
        make_user("john")
        client.login("john")
        assert client.get("/user/nobody").status_code == 404
