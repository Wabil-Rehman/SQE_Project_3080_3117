"""UI test for the whole password reset, from the request to the new login."""
from tests.ui.pages.home_page import HomePage


class TestResetPassword:

    def test_user_sets_a_new_password_from_the_email(
            self, outbox, reset_password_request_page, reset_password_page,
            login_page, account):
        reset_password_request_page.open().request_reset(account.email)
        link = outbox.reset_link_for(account.email)

        reset_password_page.open_link(link).set_password("Brand-new-1")
        assert reset_password_page.PASSWORD_CHANGED in login_page.flash_messages()

        login_page.login(account.username, "Brand-new-1")
        home = HomePage(login_page.driver, login_page.base_url)
        assert home.greeting() == f"Hi, {account.username}!"
