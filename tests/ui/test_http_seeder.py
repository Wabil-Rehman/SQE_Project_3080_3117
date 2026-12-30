"""Checks that a failed setup step stops the test instead of passing unnoticed."""
import pytest

TOO_LONG = "x" * 141


class TestHttpSeeder:

    def test_rejected_post_is_reported(self, seeder, account):
        with pytest.raises(RuntimeError, match="Your post is now live!"):
            seeder.create_post(account, TOO_LONG)

    def test_rejected_message_is_reported(self, seeder, account, other_account):
        with pytest.raises(RuntimeError, match="Your message has been sent."):
            seeder.send_message(account, other_account, TOO_LONG)
