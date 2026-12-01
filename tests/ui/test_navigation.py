"""UI tests for the navigation bar."""
import pytest

from tests.ui.pages.explore_page import ExplorePage
from tests.ui.pages.home_page import HomePage
from tests.ui.pages.messages_page import MessagesPage
from tests.ui.pages.profile_page import ProfilePage


class TestNavigation:

    def test_anonymous_navbar_shows_login_only(self, login_page):
        login_page.open()

        assert login_page.is_visible(login_page.NAV_LOGIN)
        assert not login_page.is_visible(login_page.NAV_LOGOUT, timeout=0.5)
        assert not login_page.is_visible(login_page.NAV_PROFILE, timeout=0.5)

    @pytest.mark.parametrize("action, page_class, expected_title", [
        ("go_explore", ExplorePage, "Explore - Microblog"),
        ("go_home", HomePage, "Home - Microblog"),
        ("go_messages", MessagesPage, "Welcome to Microblog"),
    ], ids=["explore", "home", "messages"])
    def test_navbar_links_open_correct_page(
            self, home_page, logged_in_account, action, page_class, expected_title):
        getattr(home_page, action)()

        target = page_class(home_page.driver, home_page.base_url)
        assert target.is_at()
        assert target.title == expected_title

    def test_profile_link_opens_own_profile(self, home_page, logged_in_account):
        home_page.go_profile()

        profile = ProfilePage(home_page.driver, home_page.base_url)
        assert profile.displayed_username() == logged_in_account.username

    def test_brand_link_goes_home(self, explore_page, logged_in_account):
        explore_page.open()
        explore_page.click(explore_page.NAV_BRAND)

        assert explore_page.heading() == f"Hi, {logged_in_account.username}!"
        assert explore_page.title == "Home - Microblog"
