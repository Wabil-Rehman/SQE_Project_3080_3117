"""Boundary value tests for PostForm (1..140 characters)."""
import pytest
from werkzeug.datastructures import MultiDict

from app.main.forms import PostForm
from tests.support.known_bug import known_bug


def validate_post(text):
    form = PostForm(formdata=MultiDict({"post": text}))
    return form.validate(), form.errors


@pytest.mark.usefixtures("request_context")
class TestPostForm:

    @pytest.mark.parametrize("length", [1, 2, 139, 140],
                             ids=["min", "min+1", "max-1", "max"])
    def test_lengths_inside_boundary_are_valid(self, length):
        ok, errors = validate_post("a" * length)
        assert ok is True, errors

    @pytest.mark.parametrize("length", [141, 500], ids=["max+1", "far-above-max"])
    def test_lengths_above_boundary_are_invalid(self, length):
        ok, errors = validate_post("a" * length)
        assert ok is False
        assert "post" in errors

    def test_empty_post_is_invalid(self):
        ok, errors = validate_post("")
        assert ok is False
        assert "This field is required." in errors["post"]

    def test_whitespace_only_post_is_invalid(self):
        ok, _ = validate_post("     ")
        assert ok is False

    @known_bug("BUG-02", "a line break counts as two characters on the server")
    def test_140_characters_with_a_line_break_are_valid(self):
        # Browsers send a line break as two characters but count it as one.
        ok, _ = validate_post("a" * 69 + "\r\n" + "b" * 70)
        assert ok is True

    def test_unicode_post_is_valid(self):
        ok, errors = validate_post("Salam! ہیلو 👋")
        assert ok is True, errors
