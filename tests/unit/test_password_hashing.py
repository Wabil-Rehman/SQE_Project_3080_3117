"""Unit tests for User.set_password / User.check_password."""
import pytest

from app.models import User


class TestPasswordHashing:

    def test_correct_password_is_accepted(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert user.check_password("cat") is True

    def test_wrong_password_is_rejected(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert user.check_password("dog") is False

    def test_password_is_not_stored_in_plain_text(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert user.password_hash != "cat"
        assert "cat" not in user.password_hash

    def test_same_password_produces_different_hashes(self):
        first = User(username="a", email="a@example.com")
        second = User(username="b", email="b@example.com")
        first.set_password("same-password")
        second.set_password("same-password")
        assert first.password_hash != second.password_hash

    def test_password_check_is_case_sensitive(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("Secret")
        assert user.check_password("secret") is False
        assert user.check_password("SECRET") is False

    def test_setting_a_new_password_replaces_the_old_one(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("old")
        user.set_password("new")
        assert user.check_password("new") is True
        assert user.check_password("old") is False

    @pytest.mark.parametrize(
        "password",
        ["", "a", "x" * 1000, "pässwörd-ünicode-密码", " spaces around "],
        ids=["empty", "single-char", "1000-chars", "unicode", "whitespace"],
    )
    def test_boundary_passwords_round_trip(self, password):
        user = User(username="susan", email="susan@example.com")
        user.set_password(password)
        assert user.check_password(password) is True

    def test_empty_password_does_not_match_real_password(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert user.check_password("") is False

    def test_hash_fits_in_database_column(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("x" * 1000)
        assert len(user.password_hash) <= 256
