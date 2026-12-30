"""Fixtures for the REST API tests."""
import pytest

from tests.support.data_factory import DEFAULT_PASSWORD


@pytest.fixture
def api(app, client):
    """An API user: a crash in microblog shows up as status 500."""
    app.config["PROPAGATE_EXCEPTIONS"] = False
    return client


@pytest.fixture
def token_for(api):
    """Factory: get an API token and return it as a request header."""

    def _token_for(username, password=DEFAULT_PASSWORD):
        response = api.post("/api/tokens", auth=(username, password))
        return {"Authorization": f"Bearer {response.get_json()['token']}"}

    return _token_for
