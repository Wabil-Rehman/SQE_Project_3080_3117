"""API: changing a user (PUT /api/users/<id>)."""
import pytest

from tests.support.known_bug import known_bug


class TestUpdateUserEndpoint:

    def test_user_can_change_their_own_profile(self, db, api, make_user, token_for):
        john = make_user("john")
        response = api.put(f"/api/users/{john.id}", headers=token_for("john"),
                           json={"username": "johnny", "about_me": "Hello"})
        assert response.status_code == 200
        db.session.refresh(john)
        assert (john.username, john.about_me) == ("johnny", "Hello")

    def test_user_cannot_change_someone_else(self, db, api, make_user, token_for):
        make_user("john")
        susan = make_user("susan")
        response = api.put(f"/api/users/{susan.id}", headers=token_for("john"),
                           json={"about_me": "hacked"})
        assert response.status_code == 403
        db.session.refresh(susan)
        assert susan.about_me is None

    def test_changing_a_user_needs_a_token(self, api, make_user):
        john = make_user("john")
        assert api.put(f"/api/users/{john.id}", json={"about_me": "x"}).status_code == 401

    @pytest.mark.parametrize("change, message", [
        ({"username": "susan"}, "please use a different username"),
        ({"email": "susan@example.com"}, "please use a different email address"),
    ], ids=["username", "email"])
    def test_taken_value_is_rejected(self, api, make_user, token_for, change, message):
        john = make_user("john")
        make_user("susan")
        response = api.put(f"/api/users/{john.id}", headers=token_for("john"), json=change)
        assert response.status_code == 400
        assert response.get_json()["message"] == message

    def test_password_cannot_be_changed_this_way(self, api, make_user, token_for):
        john = make_user("john")
        api.put(f"/api/users/{john.id}", headers=token_for("john"), json={"password": "new"})
        assert api.post("/api/tokens", auth=("john", "new")).status_code == 401

    @known_bug("BUG-08", "the API accepts data the web forms refuse")
    def test_about_me_over_140_characters_is_rejected(self, api, make_user, token_for):
        john = make_user("john")
        response = api.put(f"/api/users/{john.id}", headers=token_for("john"),
                           json={"about_me": "x" * 141})
        assert response.status_code == 400
