"""Boundary value tests for MessageForm (private messages, 1..140 chars)."""
import pytest
from werkzeug.datastructures import MultiDict

from app.main.forms import MessageForm
from tests.support.known_bug import known_bug


@pytest.mark.usefixtures("request_context")
class TestMessageForm:

    @pytest.mark.parametrize("length, expected", [
        (0, False), (1, True), (140, True), (141, False),
    ], ids=["empty", "min", "max", "max+1"])
    def test_message_length_boundaries(self, length, expected):
        form = MessageForm(formdata=MultiDict({"message": "m" * length}))
        assert form.validate() is expected

    @known_bug("BUG-02", "a line break counts as two characters on the server")
    def test_140_characters_with_a_line_break_are_valid(self):
        form = MessageForm(formdata=MultiDict({"message": "a" * 69 + "\r\n" + "b" * 70}))
        assert form.validate() is True

    def test_missing_message_field_reports_required(self):
        form = MessageForm(formdata=MultiDict({}))
        assert form.validate() is False
        assert "This field is required." in form.errors["message"]
