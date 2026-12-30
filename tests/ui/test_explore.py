"""UI tests for the Explore page and the home timeline filter."""
import pytest

from tests.support.data_factory import unique_suffix
from tests.ui.pages.profile_page import ProfilePage


class TestExplore:

    def test_explore_shows_posts_from_users_you_do_not_follow(
            self, seeder, explore_page, other_account, logged_in_account):
        text = seeder.create_post(other_account, f"public post {unique_suffix()}")

        explore_page.open()
        assert explore_page.has_post(text)

    def test_home_hides_posts_from_users_you_do_not_follow(
            self, seeder, home_page, other_account, logged_in_account):
        text = seeder.create_post(other_account, f"hidden from home {unique_suffix()}")

        home_page.open()
        assert not home_page.has_post(text)

    def test_home_shows_posts_from_followed_users(
            self, seeder, home_page, other_account, logged_in_account):
        text = seeder.create_post(other_account, f"for my followers {unique_suffix()}")
        seeder.follow(logged_in_account, other_account)

        home_page.open()
        assert home_page.has_post(text)

    def test_clicking_author_opens_their_profile(
            self, seeder, explore_page, other_account, logged_in_account):
        seeder.create_post(other_account, f"click my name {unique_suffix()}")

        explore_page.open().open_author_profile(other_account.username)

        profile = ProfilePage(explore_page.driver, explore_page.base_url)
        assert profile.displayed_username() == other_account.username

    def test_hovering_over_an_author_shows_their_card(
            self, seeder, explore_page, other_account, logged_in_account):
        seeder.create_post(other_account, f"hover over my name {unique_suffix()}")
        explore_page.open()
        if not explore_page.bootstrap_is_loaded():
            pytest.skip("Bootstrap did not load from its CDN")

        explore_page.hover_over_author(other_account.username)

        assert other_account.username in explore_page.profile_card_text()
