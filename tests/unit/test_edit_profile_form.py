"""Unit tests for EditProfileForm (username uniqueness, about-me length)."""
import pytest
from werkzeug.datastructures import MultiDict

from app.main.forms import EditProfileForm
from tests.support.known_bug import known_bug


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

    @known_bug("BUG-02", "a line break counts as two characters on the server")
    def test_140_characters_with_a_line_break_are_valid(self, make_user):
        make_user("john")
        about_me = "a" * 69 + "\r\n" + "b" * 70
        assert build_form("john", "john", about_me).validate() is True
