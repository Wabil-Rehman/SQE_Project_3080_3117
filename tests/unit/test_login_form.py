"""Unit tests for the LoginForm validators."""
import pytest
from werkzeug.datastructures import MultiDict

from app.auth.forms import LoginForm


@pytest.mark.usefixtures("request_context")
class TestLoginForm:

    def test_username_and_password_pass(self):
        form = LoginForm(formdata=MultiDict({"username": "john", "password": "pw"}))
        assert form.validate() is True

    def test_remember_me_is_optional_and_parsed(self):
        form = LoginForm(formdata=MultiDict(
            {"username": "john", "password": "pw", "remember_me": "y"}))
        assert form.validate() is True
        assert form.remember_me.data is True

    def test_remember_me_defaults_to_false(self):
        form = LoginForm(formdata=MultiDict({"username": "john", "password": "pw"}))
        form.validate()
        assert form.remember_me.data is False

    @pytest.mark.parametrize("data, missing", [
        ({"username": "", "password": "pw"}, "username"),
        ({"username": "john", "password": ""}, "password"),
        ({"username": "   ", "password": "pw"}, "username"),
    ], ids=["empty-username", "empty-password", "whitespace-username"])
    def test_missing_credentials_fail(self, data, missing):
        form = LoginForm(formdata=MultiDict(data))
        assert form.validate() is False
        assert missing in form.errors
