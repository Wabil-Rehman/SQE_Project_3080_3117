"""Unit tests for EditProfileForm (username uniqueness, about-me length)."""
import pytest
from werkzeug.datastructures import MultiDict

from app.main.forms import EditProfileForm


def build_form(original, username, about_me=""):
    return EditProfileForm(original, formdata=MultiDict(
        {"username": username, "about_me": about_me}))


@pytest.mark.usefixtures("request_context")
class TestEditProfileForm:

    def test_keeping_own_username_is_valid(self, make_user):
        make_user("john")
        assert build_form("john", "john").validate() is True

    def test_changing_to_free_username_is_valid(self, make_user):
        make_user("john")
        assert build_form("john", "johnny").validate() is True

    def test_changing_to_taken_username_is_invalid(self, make_user):
        make_user("john")
        make_user("susan")
        form = build_form("john", "susan")
        assert form.validate() is False
        assert "Please use a different username." in form.errors["username"]

    def test_empty_username_is_invalid(self, make_user):
        make_user("john")
        form = build_form("john", "")
        assert form.validate() is False
        assert "username" in form.errors

    @pytest.mark.parametrize("length, expected", [
        (0, True), (1, True), (140, True), (141, False),
    ], ids=["empty", "min", "max", "max+1"])
    def test_about_me_length_boundaries(self, make_user, length, expected):
        make_user("john")
        assert build_form("john", "john", "b" * length).validate() is expected
