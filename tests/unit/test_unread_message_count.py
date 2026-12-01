"""Unit tests for private messages and User.unread_message_count."""
from datetime import datetime, timedelta, timezone

from app.models import Message


class TestUnreadMessageCount:

    @staticmethod
    def _send(db, sender, recipient, body="hi", timestamp=None):
        msg = Message(author=sender, recipient=recipient, body=body)
        if timestamp is not None:
            msg.timestamp = timestamp
        db.session.add(msg)
        db.session.commit()
        return msg

    def test_new_user_has_no_unread_messages(self, make_user):
        assert make_user("john").unread_message_count() == 0

    def test_received_messages_are_counted(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        self._send(db, susan, john)
        self._send(db, susan, john)
        assert john.unread_message_count() == 2

    def test_sent_messages_are_not_counted_for_sender(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        self._send(db, john, susan)
        assert john.unread_message_count() == 0
        assert susan.unread_message_count() == 1

    def test_reading_messages_resets_the_count(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        past = datetime.now(timezone.utc) - timedelta(minutes=5)
        self._send(db, susan, john, timestamp=past)
        john.last_message_read_time = datetime.now(timezone.utc)
        db.session.commit()
        assert john.unread_message_count() == 0

    def test_only_messages_after_last_read_are_counted(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        now = datetime.now(timezone.utc)
        self._send(db, susan, john, "old", now - timedelta(hours=2))
        john.last_message_read_time = now - timedelta(hours=1)
        db.session.commit()
        self._send(db, susan, john, "new", now)
        assert john.unread_message_count() == 1

    def test_message_relationships(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        msg = self._send(db, john, susan, "hello susan")
        assert msg.author == john
        assert msg.recipient == susan
        assert db.session.scalars(susan.messages_received.select()).all() == [msg]
        assert db.session.scalars(john.messages_sent.select()).all() == [msg]
        assert repr(msg) == "<Message hello susan>"
