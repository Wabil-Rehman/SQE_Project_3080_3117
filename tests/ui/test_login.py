"""UI tests for signing in."""
import pytest

from tests.support.known_bug import known_bug
from tests.ui.pages.explore_page import ExplorePage
from tests.ui.pages.home_page import HomePage
from tests.ui.pages.register_page import RegisterPage
from tests.ui.pages.reset_password_request_page import ResetPasswordRequestPage


class TestLogin:

    @pytest.mark.smoke
    def test_valid_login_shows_personal_greeting(self, login_page, account):
        login_page.open().login_as(account)

        home = HomePage(login_page.driver, login_page.base_url)
        home.wait_for_url_contains("/index")
        assert home.greeting() == f"Hi, {account.username}!"
        assert home.is_logged_in()
        assert home.title == "Home - Microblog"

    def test_wrong_password_is_rejected(self, login_page, account):
        login_page.open().login(account.username, "wrong-password")

        assert login_page.wait_for_flash(login_page.INVALID_CREDENTIALS)
        assert login_page.is_at()
        assert not login_page.is_logged_in()

    def test_unknown_username_is_rejected(self, login_page):
        login_page.open().login("no_such_user_xyz", "whatever")

        assert login_page.INVALID_CREDENTIALS in login_page.wait_for_flash(
            login_page.INVALID_CREDENTIALS)
        assert not login_page.is_logged_in()

    def test_username_is_case_sensitive(self, login_page, account):
        login_page.open().login(account.username.upper(), account.password)

        assert login_page.wait_for_flash(login_page.INVALID_CREDENTIALS)

    @pytest.mark.parametrize("username, password, empty_field", [
        ("", "secret", "USERNAME"),
        ("someone", "", "PASSWORD"),
    ], ids=["empty-username", "empty-password"])
    def test_empty_field_is_blocked_by_required_validation(
            self, login_page, username, password, empty_field):
        login_page.open().login(username, password)

        assert login_page.is_at()
        assert login_page.is_browser_invalid(getattr(login_page, empty_field))
        assert login_page.flash_messages() == []

    def test_login_with_remember_me(self, login_page, account):
        login_page.open().login_as(account, remember_me=True)

        home = HomePage(login_page.driver, login_page.base_url)
        home.wait_for_url_contains("/index")
        cookie_names = {c["name"] for c in login_page.driver.get_cookies()}
        assert "remember_token" in cookie_names

    def test_login_redirects_back_to_requested_page(self, login_page, account):
        explore = ExplorePage(login_page.driver, login_page.base_url)
        explore.open()  # anonymous -> redirected to login with ?next=/explore
        assert "next=" in login_page.current_url

        login_page.login_as(account)
        explore.wait_for_url_contains("/explore")
        assert explore.heading() == f"Hi, {account.username}!"
        assert explore.title == "Explore - Microblog"

    @pytest.mark.parametrize("address", [
        "http://example.invalid/",
        pytest.param("http:///example.invalid/", marks=known_bug(
            "BUG-03", "login can redirect to another site")),
    ], ids=["full-address", "three-slashes"])
    def test_login_never_leads_to_another_site(self, login_page, account, base_url, address):
        login_page.open(f"/auth/login?next={address}")
        login_page.login_as(account)

        assert login_page.current_url.startswith(base_url)

    def test_register_link_opens_registration_page(self, login_page):
        login_page.open().go_to_register()

        register = RegisterPage(login_page.driver, login_page.base_url)
        assert register.is_at()
        assert register.heading() == "Register"

    def test_reset_link_opens_reset_page(self, login_page):
        login_page.open().go_to_reset_password()

        reset = ResetPasswordRequestPage(login_page.driver, login_page.base_url)
        assert reset.is_at()
        assert reset.heading() == "Reset Password"
