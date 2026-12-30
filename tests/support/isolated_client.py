"""IsolatedClient: Flask test client whose requests share nothing with the test."""
import contextvars

from flask.testing import FlaskClient

from tests.support.data_factory import DEFAULT_PASSWORD


class IsolatedClient(FlaskClient):
    """Runs each request in its own context, as the real server does.

    The unit tests keep an app context open so they can use the database. Flask
    would reuse that context for every request, and then the logged-in user and
    unsaved database changes leak from one request into the next.
    """

    def open(self, *args, **kwargs):
        return contextvars.Context().run(super().open, *args, **kwargs)

    def login(self, username, password=DEFAULT_PASSWORD, next_url=None):
        """Submit the login form. The outcome is checked by the test."""
        query = {"next": next_url} if next_url else None
        return self.post("/auth/login", query_string=query,
                         data={"username": username, "password": password})
