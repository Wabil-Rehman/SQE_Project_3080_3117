"""Unit tests for User.to_dict / User.from_dict used by the REST API."""
from app.models import User


class TestUserSerialization:

    def test_to_dict_contains_public_fields(self, make_user):
        data = make_user("john").to_dict()
        assert data["username"] == "john"
        assert data["post_count"] == 0
        assert data["follower_count"] == 0
        assert data["following_count"] == 0
        assert set(data["_links"]) == {"self", "followers", "following", "avatar"}

    def test_email_is_hidden_by_default(self, make_user):
        assert "email" not in make_user("john").to_dict()

    def test_email_is_included_when_requested(self, make_user):
        data = make_user("john").to_dict(include_email=True)
        assert data["email"] == "john@example.com"

    def test_to_dict_reflects_posts_and_follows(self, db, make_user, make_post):
        john, susan = make_user("john"), make_user("susan")
        make_post(john, "one")
        make_post(john, "two")
        susan.follow(john)
        db.session.commit()
        data = john.to_dict()
        assert data["post_count"] == 2
        assert data["follower_count"] == 1

    def test_from_dict_sets_fields_and_password_for_new_user(self):
        user = User()
        user.from_dict({"username": "amy", "email": "amy@example.com",
                        "about_me": "hello", "password": "pw"}, new_user=True)
        assert (user.username, user.email, user.about_me) == (
            "amy", "amy@example.com", "hello")
        assert user.check_password("pw")

    def test_from_dict_ignores_password_for_existing_user(self, make_user):
        john = make_user("john", password="original")
        john.from_dict({"password": "hacked"})
        assert john.check_password("original")
        assert not john.check_password("hacked")

    def test_from_dict_ignores_unknown_fields(self, make_user):
        john = make_user("john")
        john.from_dict({"id": 999, "is_admin": True})
        assert john.id != 999
        assert not hasattr(john, "is_admin")

    def test_from_dict_partial_update_keeps_other_fields(self, make_user):
        john = make_user("john")
        john.from_dict({"about_me": "new bio"})
        assert john.username == "john"
        assert john.about_me == "new bio"
