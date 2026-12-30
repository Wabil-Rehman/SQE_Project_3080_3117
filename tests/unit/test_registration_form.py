"""Unit tests for the RegistrationForm validators."""
import pytest
from werkzeug.datastructures import MultiDict

from app.auth.forms import RegistrationForm
from tests.support.known_bug import known_bug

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

    @pytest.mark.parametrize("length, expected", [
        (1, True), (64, True),
        pytest.param(65, False, marks=known_bug(
            "BUG-05", "usernames longer than the 64-character column are accepted")),
    ], ids=["min", "max", "max+1"])
    def test_username_length_boundaries(self, length, expected):
        assert build_form(username="u" * length).validate() is expected

    @known_bug("BUG-06", "a username with a slash has no working profile page")
    def test_username_with_a_slash_is_invalid(self):
        assert build_form(username="a/b").validate() is False

    @known_bug("BUG-09", "the same email address can register twice in different case")
    def test_duplicate_email_in_other_case_fails(self, make_user):
        make_user("someone", email="used@example.com")
        assert build_form(email="Used@Example.com").validate() is False
