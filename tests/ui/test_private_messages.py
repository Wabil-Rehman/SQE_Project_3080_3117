"""UI tests for sending and reading private messages."""
import pytest

from tests.support.data_factory import unique_suffix
from tests.ui.pages.send_message_page import SendMessagePage


class TestPrivateMessages:

    @pytest.mark.smoke
    def test_sending_a_message_shows_confirmation(
            self, profile_page, other_account, logged_in_account):
        profile_page.open_for(other_account.username).go_to_send_message()

        send_page = SendMessagePage(profile_page.driver, profile_page.base_url)
        assert send_page.heading() == f"Send Message to {other_account.username}"
        send_page.send(f"Hi there {unique_suffix()}")

        assert send_page.SENT in send_page.wait_for_flash(send_page.SENT)
        assert profile_page.displayed_username() == other_account.username

    def test_recipient_sees_message_in_inbox(
            self, seeder, login_page, messages_page, account, other_account):
        body = f"Secret note {unique_suffix()}"
        seeder.send_message(other_account, account, body)

        login_page.open().login_as(account)
        login_page.wait_for_url_contains("/index")
        messages_page.open()

        assert messages_page.heading() == "Messages"
        assert body in messages_page.message_texts()
        assert other_account.username in messages_page.senders()

    def test_unread_badge_shows_new_message_count(
            self, seeder, login_page, home_page, account, other_account):
        seeder.send_message(other_account, account, "one")
        seeder.send_message(other_account, account, "two")

        login_page.open().login_as(account)
        home_page.wait_for_url_contains("/index")

        assert home_page.unread_message_count() == 2

    def test_opening_inbox_clears_unread_badge(
            self, seeder, login_page, messages_page, account, other_account):
        seeder.send_message(other_account, account, "read me")
        login_page.open().login_as(account)
        login_page.wait_for_url_contains("/index")
        assert login_page.unread_message_count() == 1

        messages_page.open()

        assert messages_page.unread_message_count() == 0

    def test_badge_appears_without_reloading_the_page(
            self, seeder, home_page, logged_in_account, other_account):
        home_page.open()
        assert home_page.unread_message_count() == 0

        seeder.send_message(other_account, logged_in_account, "are you there?")

        home_page.wait_for_unread_count(1)

    def test_empty_message_is_blocked(self, send_message_page, other_account, logged_in_account):
        send_message_page.open_for(other_account.username).submit()

        assert send_message_page.is_browser_invalid(send_message_page.MESSAGE)
        assert send_message_page.flash_messages() == []

    def test_message_to_unknown_user_shows_not_found(
            self, send_message_page, logged_in_account):
        send_message_page.open_for("nobody_by_this_name")

        assert send_message_page.heading() == "Not Found"
