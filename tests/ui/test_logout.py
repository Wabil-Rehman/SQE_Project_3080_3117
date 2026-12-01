"""UI tests for signing out."""
import pytest

from tests.ui.pages.login_page import LoginPage


class TestLogout:

    @pytest.mark.smoke
    def test_logout_returns_to_anonymous_state(self, home_page, logged_in_account):
        home_page.logout()

        login = LoginPage(home_page.driver, home_page.base_url)
        login.wait_for_url_contains(login.PATH)
        assert not login.is_logged_in()
        assert login.is_visible(login.NAV_LOGIN)

    def test_protected_page_needs_login_after_logout(self, home_page, logged_in_account):
        home_page.logout()
        home_page.open()

        login = LoginPage(home_page.driver, home_page.base_url)
        assert login.is_at()
        assert login.LOGIN_REQUIRED in login.flash_messages()
