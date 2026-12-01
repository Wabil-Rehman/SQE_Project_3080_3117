"""Unit tests for the JWT password-reset token."""
import jwt

from app.models import User


class TestResetPasswordToken:

    def test_valid_token_returns_the_user(self, make_user):
        john = make_user("john")
        token = john.get_reset_password_token()
        assert User.verify_reset_password_token(token) == john

    def test_token_is_a_string(self, make_user):
        token = make_user("john").get_reset_password_token()
        assert isinstance(token, str) and token.count(".") == 2

    def test_tokens_are_user_specific(self, make_user):
        john, susan = make_user("john"), make_user("susan")
        assert User.verify_reset_password_token(
            susan.get_reset_password_token()) == susan
        assert User.verify_reset_password_token(
            john.get_reset_password_token()) != susan

    def test_expired_token_is_rejected(self, make_user):
        token = make_user("john").get_reset_password_token(expires_in=-1)
        assert User.verify_reset_password_token(token) is None

    def test_tampered_token_is_rejected(self, make_user):
        token = make_user("john").get_reset_password_token()
        tampered = token[:-2] + ("aa" if not token.endswith("aa") else "bb")
        assert User.verify_reset_password_token(tampered) is None

    def test_token_signed_with_other_secret_is_rejected(self, make_user):
        john = make_user("john")
        forged = jwt.encode({"reset_password": john.id, "exp": 9999999999},
                            "attacker-secret-key-that-is-32-bytes-long", algorithm="HS256")
        assert User.verify_reset_password_token(forged) is None

    def test_garbage_token_is_rejected(self):
        assert User.verify_reset_password_token("not-a-token") is None

    def test_empty_token_is_rejected(self):
        assert User.verify_reset_password_token("") is None

    def test_token_for_unknown_user_returns_none(self, app):
        token = jwt.encode({"reset_password": 999, "exp": 9999999999},
                           app.config["SECRET_KEY"], algorithm="HS256")
        assert User.verify_reset_password_token(token) is None
