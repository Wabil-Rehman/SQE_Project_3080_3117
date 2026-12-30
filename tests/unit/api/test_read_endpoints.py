"""API: reading users, followers and following."""
import pytest


def usernames(response):
    return [user["username"] for user in response.get_json()["items"]]


class TestReadEndpoints:

    @pytest.mark.parametrize("path", [
        "/api/users", "/api/users/1", "/api/users/1/followers", "/api/users/1/following"])
    @pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong-token"}],
                             ids=["no-token", "wrong-token"])
    def test_reading_needs_a_valid_token(self, api, make_user, path, headers):
        make_user("john")
        assert api.get(path, headers=headers).status_code == 401

    def test_user_is_returned_without_private_data(self, api, make_user, token_for):
        make_user("john")
        susan = make_user("susan")
        user = api.get(f"/api/users/{susan.id}", headers=token_for("john")).get_json()
        assert user["username"] == "susan"
        assert "email" not in user
        assert "password_hash" not in user

    def test_unknown_user_returns_404_as_json(self, api, make_user, token_for):
        make_user("john")
        response = api.get("/api/users/999", headers=token_for("john"))
        assert response.status_code == 404
        assert response.get_json() == {"error": "Not Found"}

    def test_followers_and_following_are_not_mixed_up(self, db, api, make_user, token_for):
        john, susan = make_user("john"), make_user("susan")
        john.follow(susan)
        db.session.commit()
        token = token_for("john")

        assert usernames(api.get(f"/api/users/{susan.id}/followers", headers=token)) == ["john"]
        assert usernames(api.get(f"/api/users/{susan.id}/following", headers=token)) == []
        assert usernames(api.get(f"/api/users/{john.id}/following", headers=token)) == ["susan"]

    def test_user_list_is_split_into_pages(self, api, make_user, token_for):
        for number in range(1, 6):
            make_user(f"user{number}")
        token = token_for("user1")

        first = api.get("/api/users?per_page=3", headers=token)
        assert usernames(first) == ["user1", "user2", "user3"]
        assert first.get_json()["_meta"] == {
            "page": 1, "per_page": 3, "total_pages": 2, "total_items": 5}
        assert first.get_json()["_links"]["prev"] is None

        second = api.get(first.get_json()["_links"]["next"], headers=token)
        assert usernames(second) == ["user4", "user5"]
        assert second.get_json()["_links"]["next"] is None

    @pytest.mark.parametrize("asked, given", [(99, 99), (100, 100), (101, 100)])
    def test_page_size_is_limited_to_100(self, api, make_user, token_for, asked, given):
        make_user("john")
        response = api.get(f"/api/users?per_page={asked}", headers=token_for("john"))
        assert response.get_json()["_meta"]["per_page"] == given
