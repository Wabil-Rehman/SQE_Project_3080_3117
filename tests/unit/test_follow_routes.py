"""Route tests for the Follow and Unfollow buttons."""
import pytest


class TestFollowRoutes:

    def test_follow_is_saved(self, client, logged_in_user, make_user):
        susan = make_user("susan")
        response = client.post("/follow/susan", follow_redirects=True)
        assert b"You are following susan!" in response.data
        assert logged_in_user.is_following(susan)

    def test_unfollow_is_saved(self, client, logged_in_user, make_user):
        susan = make_user("susan")
        client.post("/follow/susan")
        response = client.post("/unfollow/susan", follow_redirects=True)
        assert b"You are not following susan." in response.data
        assert not logged_in_user.is_following(susan)

    def test_following_yourself_is_refused(self, client, logged_in_user):
        response = client.post("/follow/john", follow_redirects=True)
        assert b"You cannot follow yourself!" in response.data
        assert logged_in_user.following_count() == 0

    def test_unfollowing_yourself_is_refused(self, client, logged_in_user):
        response = client.post("/unfollow/john", follow_redirects=True)
        assert b"You cannot unfollow yourself!" in response.data

    @pytest.mark.parametrize("action", ["follow", "unfollow"])
    def test_unknown_user_is_reported(self, client, logged_in_user, action):
        response = client.post(f"/{action}/ghost", follow_redirects=True)
        assert b"User ghost not found." in response.data

    @pytest.mark.parametrize("action", ["follow", "unfollow"])
    def test_opening_the_address_is_not_allowed(self, client, logged_in_user, action):
        assert client.get(f"/{action}/john").status_code == 405

    def test_follow_without_csrf_token_is_ignored(
            self, app, client, logged_in_user, make_user):
        susan = make_user("susan")
        app.config["WTF_CSRF_ENABLED"] = True
        client.post("/follow/susan")
        assert not logged_in_user.is_following(susan)

    def test_unfollow_without_csrf_token_is_ignored(
            self, app, client, logged_in_user, make_user):
        susan = make_user("susan")
        client.post("/follow/susan")
        app.config["WTF_CSRF_ENABLED"] = True
        client.post("/unfollow/susan")
        assert logged_in_user.is_following(susan)
