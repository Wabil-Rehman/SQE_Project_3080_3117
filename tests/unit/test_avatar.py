"""Unit tests for User.avatar (Gravatar URL generation)."""
from hashlib import md5

import pytest

from app.models import User

GRAVATAR = "https://www.gravatar.com/avatar/"


class TestAvatar:

    def test_avatar_url_matches_known_gravatar_hash(self):
        user = User(username="john", email="john@example.com")
        assert user.avatar(128) == (
            GRAVATAR + "d4c74594d841139328695756648b6bd6?d=identicon&s=128"
        )

    def test_avatar_uses_md5_of_lowercase_email(self):
        user = User(username="john", email="john@example.com")
        digest = md5(b"john@example.com").hexdigest()
        assert digest in user.avatar(64)

    def test_avatar_ignores_email_case(self):
        lower = User(username="a", email="john@example.com")
        mixed = User(username="b", email="John@Example.COM")
        assert lower.avatar(80) == mixed.avatar(80)

    def test_different_emails_get_different_avatars(self):
        first = User(username="a", email="a@example.com")
        second = User(username="b", email="b@example.com")
        assert first.avatar(80) != second.avatar(80)

    def test_avatar_uses_identicon_default(self):
        user = User(username="john", email="john@example.com")
        assert "d=identicon" in user.avatar(80)

    @pytest.mark.parametrize("size", [1, 36, 70, 128, 256, 2048])
    def test_avatar_size_is_passed_to_url(self, size):
        user = User(username="john", email="john@example.com")
        assert user.avatar(size).endswith(f"&s={size}")
