"""Unit tests for the REST API bearer token (get/check/revoke)."""
import re
from datetime import datetime, timedelta, timezone

from app.models import User


class TestApiToken:

    def test_new_token_is_32_hex_characters(self, make_user):
        token = make_user("john").get_token()
        assert re.fullmatch(r"[0-9a-f]{32}", token)

    def test_valid_token_identifies_user(self, db, make_user):
        john = make_user("john")
        token = john.get_token()
        db.session.commit()
        assert User.check_token(token) == john

    def test_same_token_is_reused_while_valid(self, db, make_user):
        john = make_user("john")
        first = john.get_token()
        db.session.commit()
        assert john.get_token() == first

    def test_token_close_to_expiry_is_renewed(self, db, make_user):
        john = make_user("john")
        first = john.get_token(expires_in=30)  # < 60 s safety margin
        db.session.commit()
        assert john.get_token() != first

    def test_new_token_is_valid_for_one_hour(self, make_user):
        john = make_user("john")
        john.get_token()
        lifetime = john.token_expiration - datetime.now(timezone.utc)
        assert timedelta(minutes=59) < lifetime <= timedelta(hours=1)

    def test_revoked_token_is_rejected(self, db, make_user):
        john = make_user("john")
        token = john.get_token()
        db.session.commit()
        john.revoke_token()
        db.session.commit()
        assert User.check_token(token) is None

    def test_expired_token_is_rejected(self, db, make_user):
        john = make_user("john")
        token = john.get_token()
        john.token_expiration = datetime.now(timezone.utc) - timedelta(seconds=5)
        db.session.commit()
        assert User.check_token(token) is None

    def test_unknown_token_is_rejected(self, make_user):
        make_user("john").get_token()
        assert User.check_token("0" * 32) is None

    def test_tokens_differ_between_users(self, db, make_user):
        assert make_user("john").get_token() != make_user("susan").get_token()
