"""Unit tests for User.add_notification and Notification.get_data."""
import pytest

from app.models import Notification


class TestNotifications:

    def test_notification_is_stored_with_payload(self, db, make_user):
        john = make_user("john")
        john.add_notification("unread_message_count", 3)
        db.session.commit()

        notes = db.session.scalars(john.notifications.select()).all()
        assert len(notes) == 1
        assert notes[0].name == "unread_message_count"
        assert notes[0].get_data() == 3

    def test_same_name_replaces_previous_notification(self, db, make_user):
        john = make_user("john")
        john.add_notification("unread_message_count", 1)
        db.session.commit()
        john.add_notification("unread_message_count", 5)
        db.session.commit()

        notes = db.session.scalars(john.notifications.select()).all()
        assert [n.get_data() for n in notes] == [5]

    def test_different_names_are_kept_separately(self, db, make_user):
        john = make_user("john")
        john.add_notification("unread_message_count", 1)
        john.add_notification("task_progress", {"task_id": "t1", "progress": 50})
        db.session.commit()
        names = sorted(n.name for n in db.session.scalars(john.notifications.select()))
        assert names == ["task_progress", "unread_message_count"]

    @pytest.mark.parametrize(
        "payload", [0, "text", [1, 2, 3], {"task_id": "abc", "progress": 100}, None]
    )
    def test_payload_survives_json_round_trip(self, db, make_user, payload):
        john = make_user("john")
        note = john.add_notification("anything", payload)
        db.session.commit()
        assert db.session.get(Notification, note.id).get_data() == payload

    def test_notifications_are_per_user(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        john.add_notification("unread_message_count", 2)
        db.session.commit()
        assert db.session.scalars(susan.notifications.select()).all() == []
