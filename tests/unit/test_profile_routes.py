"""Route tests for the profile card and the "last seen" time."""
from datetime import datetime


class TestProfileRoutes:

    def test_visiting_a_page_updates_last_seen(self, db, client, logged_in_user):
        logged_in_user.last_seen = datetime(2020, 1, 1)
        db.session.commit()

        client.get("/index")

        db.session.refresh(logged_in_user)
        assert logged_in_user.last_seen.year > 2020

    def test_card_of_another_user_has_a_follow_button(self, client, logged_in_user, make_user):
        make_user("susan")
        card = client.get("/user/susan/popup").text
        assert ">susan</a>" in card
        assert 'value="Follow"' in card

    def test_own_card_has_no_follow_button(self, client, logged_in_user):
        card = client.get("/user/john/popup").text
        assert ">john</a>" in card
        assert 'value="Follow"' not in card
