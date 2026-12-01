"""UI tests for requesting a password reset email."""
from tests.ui.pages.login_page import LoginPage


class TestResetPasswordRequest:

    def test_known_email_shows_instructions_message(
            self, reset_password_request_page, account):
        reset_password_request_page.open().request_reset(account.email)

        login = LoginPage(reset_password_request_page.driver,
                          reset_password_request_page.base_url)
        login.wait_for_url_contains(login.PATH)
        assert reset_password_request_page.INSTRUCTIONS_SENT in login.flash_messages()

    def test_unknown_email_shows_same_message(self, reset_password_request_page):
        """The app must not reveal which emails are registered."""
        reset_password_request_page.open().request_reset("nobody@example.com")

        login = LoginPage(reset_password_request_page.driver,
                          reset_password_request_page.base_url)
        login.wait_for_url_contains(login.PATH)
        assert reset_password_request_page.INSTRUCTIONS_SENT in login.flash_messages()

    def test_invalid_email_format_is_rejected(self, reset_password_request_page):
        reset_password_request_page.open().request_reset("not-an-email")

        assert reset_password_request_page.is_at()
        assert reset_password_request_page.INVALID_EMAIL in \
            reset_password_request_page.field_errors()

    def test_logged_in_user_is_sent_home(self, reset_password_request_page, logged_in_account):
        reset_password_request_page.open()

        assert reset_password_request_page.current_url.rstrip("/").endswith("/index")
