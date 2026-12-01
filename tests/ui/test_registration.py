"""UI tests for creating a new account."""
import pytest

from tests.ui.pages.home_page import HomePage
from tests.ui.pages.login_page import LoginPage
from tests.ui.support.account import Account


class TestRegistration:

    @pytest.mark.smoke
    def test_successful_registration_redirects_to_login(self, register_page):
        new = Account.generate("reg")
        register_page.open().register(new.username, new.email, new.password)

        login = LoginPage(register_page.driver, register_page.base_url)
        login.wait_for_url_contains(login.PATH)
        assert register_page.SUCCESS in login.flash_messages()

    def test_new_account_can_log_in(self, register_page):
        new = Account.generate("reg")
        register_page.open().register(new.username, new.email, new.password)
        login = LoginPage(register_page.driver, register_page.base_url)
        login.wait_for_url_contains(login.PATH)

        login.login_as(new)

        home = HomePage(login.driver, login.base_url)
        home.wait_for_url_contains("/index")
        assert home.greeting() == f"Hi, {new.username}!"

    def test_duplicate_username_is_rejected(self, register_page, account):
        register_page.open().register(account.username, "fresh@example.com", "pw")

        assert register_page.is_at()
        assert register_page.USERNAME_TAKEN in register_page.field_errors()

    def test_duplicate_email_is_rejected(self, register_page, account):
        fresh = Account.generate("reg")
        register_page.open().register(fresh.username, account.email, "pw")

        assert register_page.EMAIL_TAKEN in register_page.field_errors()

    @pytest.mark.parametrize("bad_email", ["plainaddress", "missing-domain@", "@no-user.com"])
    def test_invalid_email_is_rejected(self, register_page, bad_email):
        fresh = Account.generate("reg")
        register_page.open().register(fresh.username, bad_email, "pw")

        assert register_page.INVALID_EMAIL in register_page.field_errors()

    def test_password_mismatch_is_rejected(self, register_page):
        fresh = Account.generate("reg")
        register_page.open().register(fresh.username, fresh.email, "pw1", "pw2")

        assert register_page.PASSWORD_MISMATCH in register_page.field_errors()

    def test_empty_form_is_blocked_by_required_validation(self, register_page):
        register_page.open()
        register_page.click(register_page.SUBMIT)

        assert register_page.is_at()
        assert register_page.is_browser_invalid(register_page.USERNAME)
