"""UI tests for pages that require login and for missing pages."""
import pytest

from tests.ui.pages.login_page import LoginPage
from tests.ui.pages.not_found_page import NotFoundPage


class TestAccessControl:

    @pytest.mark.parametrize("path", ["/index", "/explore", "/edit_profile", "/messages"])
    def test_anonymous_user_is_redirected_to_login(self, driver, base_url, path):
        login = LoginPage(driver, base_url)
        login.open(path)

        assert login.is_at()
        assert f"next={path.replace('/', '%2F')}" in login.current_url
        assert login.LOGIN_REQUIRED in login.flash_messages()

    def test_logged_in_user_skips_login_page(self, login_page, logged_in_account):
        login_page.open()

        assert login_page.current_url.rstrip("/").endswith("/index")

    def test_unknown_profile_shows_404_page(self, driver, base_url, logged_in_account):
        page = NotFoundPage(driver, base_url).open("/user/this_user_does_not_exist")

        assert page.is_displayed()
        page.go_back_home()
        assert page.heading() == f"Hi, {logged_in_account.username}!"

    def test_unknown_url_shows_404_page(self, driver, base_url):
        page = NotFoundPage(driver, base_url).open("/no/such/page")

        assert page.is_displayed()
        assert page.title == "Welcome to Microblog"
