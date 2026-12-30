"""Route tests for private messages, the inbox and live notifications."""
from datetime import datetime, timedelta, timezone

import pytest

from app.models import Message
from tests.support.html import post_texts


@pytest.fixture
def fill_inbox(db, logged_in_user, make_user):
    """Factory: messages to john numbered from 1 (oldest), one minute apart."""

    def _fill_inbox(count):
        susan = make_user("susan")
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for number in range(1, count + 1):
            db.session.add(Message(
                author=susan, recipient=logged_in_user, body=f"message {number}",
                timestamp=start + timedelta(minutes=number)))
        db.session.commit()

    return _fill_inbox


class TestMessageRoutes:

    def test_sent_message_reaches_the_inbox(
            self, client, client_for, logged_in_user, make_user):
        make_user("susan")
        client.post("/send_message/susan", data={"message": "hello"})
        assert post_texts(client_for("susan").get("/messages")) == ["hello"]

    def test_message_over_140_characters_is_not_sent(self, client, logged_in_user, make_user):
        susan = make_user("susan")
        response = client.post("/send_message/susan", data={"message": "m" * 141})
        assert b"Field must be between 1 and 140 characters long." in response.data
        assert susan.unread_message_count() == 0

    def test_newest_message_comes_first(self, client, fill_inbox):
        fill_inbox(3)
        assert post_texts(client.get("/messages")) == ["message 3", "message 2", "message 1"]

    def test_message_26_is_on_the_second_page(self, client, fill_inbox):
        fill_inbox(26)
        assert len(post_texts(client.get("/messages"))) == 25
        assert post_texts(client.get("/messages?page=2")) == ["message 1"]

    def test_recipient_is_notified_of_a_new_message(
            self, client, client_for, logged_in_user, make_user):
        make_user("susan")
        client.post("/send_message/susan", data={"message": "one"})
        client.post("/send_message/susan", data={"message": "two"})

        [notification] = client_for("susan").get("/notifications").get_json()
        assert notification["name"] == "unread_message_count"
        assert notification["data"] == 2

    def test_opening_the_inbox_marks_messages_as_read(
            self, db, client, fill_inbox, logged_in_user):
        fill_inbox(2)
        assert logged_in_user.unread_message_count() == 2

        client.get("/messages")

        db.session.refresh(logged_in_user)
        assert logged_in_user.unread_message_count() == 0

    def test_opening_the_inbox_resets_the_notification(self, client, fill_inbox):
        fill_inbox(2)
        client.get("/messages")
        [notification] = client.get("/notifications").get_json()
        assert notification["data"] == 0

    def test_notifications_already_seen_are_not_sent_again(self, client, fill_inbox):
        fill_inbox(1)
        client.get("/messages")
        [notification] = client.get("/notifications").get_json()
        response = client.get("/notifications", query_string={"since": notification["timestamp"]})
        assert response.get_json() == []
