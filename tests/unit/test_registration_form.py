"""Unit tests for the RegistrationForm validators."""
import pytest
from werkzeug.datastructures import MultiDict

from app.auth.forms import RegistrationForm

VALID = {"username": "newbie", "email": "newbie@example.com",
         "password": "secret", "password2": "secret"}


def build_form(**overrides):
    data = {**VALID, **overrides}
    return RegistrationForm(formdata=MultiDict(data))


@pytest.mark.usefixtures("request_context")
class TestRegistrationForm:

    def test_valid_data_passes(self):
        form = build_form()
        assert form.validate() is True, form.errors

    @pytest.mark.parametrize("field", ["username", "email", "password", "password2"])
    def test_missing_required_field_fails(self, field):
        form = build_form(**{field: ""})
        assert form.validate() is False
        assert field in form.errors

    @pytest.mark.parametrize("email", ["plainaddress", "no-at-sign.com",
                                       "user@", "@example.com"])
    def test_invalid_email_fails(self, email):
        form = build_form(email=email)
        assert form.validate() is False
        assert "Invalid email address." in form.errors["email"]

    def test_password_mismatch_fails(self):
        form = build_form(password2="different")
        assert form.validate() is False
        assert "password2" in form.errors

    def test_duplicate_username_fails(self, make_user):
        make_user("taken")
        form = build_form(username="taken")
        assert form.validate() is False
        assert "Please use a different username." in form.errors["username"]

    def test_duplicate_email_fails(self, make_user):
        make_user("someone", email="used@example.com")
        form = build_form(email="used@example.com")
        assert form.validate() is False
        assert "Please use a different email address." in form.errors["email"]

    def test_username_check_is_exact_match(self, make_user):
        make_user("taken")
        assert build_form(username="taken2").validate() is True
