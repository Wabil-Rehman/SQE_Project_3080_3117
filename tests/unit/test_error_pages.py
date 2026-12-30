"""Error pages: HTML for a browser, JSON for a program."""
import pytest

BROWSER = {"Accept": "text/html"}
PROGRAM = {"Accept": "application/json"}


@pytest.fixture
def crashing_app(app, monkeypatch):
    """microblog with a broken page, showing errors as a real visitor sees them."""

    def crash(*args, **kwargs):
        raise RuntimeError("deliberate crash")

    monkeypatch.setattr("app.main.routes.render_template", crash)
    app.config["PROPAGATE_EXCEPTIONS"] = False
    return app


class TestErrorPages:

    def test_missing_page_in_a_browser(self, client):
        response = client.get("/no/such/page", headers=BROWSER)
        assert response.status_code == 404
        assert "<h1>Not Found</h1>" in response.text

    def test_missing_page_for_a_program(self, client):
        response = client.get("/no/such/page", headers=PROGRAM)
        assert response.status_code == 404
        assert response.get_json() == {"error": "Not Found"}

    def test_crash_in_a_browser(self, crashing_app, client, logged_in_user):
        response = client.get("/explore", headers=BROWSER)
        assert response.status_code == 500
        assert "<h1>An unexpected error has occurred</h1>" in response.text
        assert "deliberate crash" not in response.text

    def test_crash_for_a_program(self, crashing_app, client, logged_in_user):
        response = client.get("/explore", headers=PROGRAM)
        assert response.status_code == 500
        assert response.get_json() == {"error": "Internal Server Error"}
