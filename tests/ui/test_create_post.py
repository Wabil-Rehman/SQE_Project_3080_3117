"""UI tests for publishing posts from the home page."""
import pytest

from tests.support.data_factory import unique_suffix
from tests.support.known_bug import known_bug


class TestCreatePost:

    @pytest.mark.smoke
    def test_published_post_appears_at_top_of_timeline(self, home_page, logged_in_account):
        text = f"Hello from Selenium {unique_suffix()}"
        home_page.publish_post(text)

        assert home_page.POST_PUBLISHED in home_page.wait_for_flash(home_page.POST_PUBLISHED)
        assert home_page.latest_post_text() == text
        assert home_page.post_authors()[0] == logged_in_account.username

    def test_form_is_cleared_after_publishing(self, home_page, logged_in_account):
        home_page.publish_post(f"clear me {unique_suffix()}")
        home_page.wait_for_flash(home_page.POST_PUBLISHED)

        assert home_page.post_input_value() == ""

    def test_posts_are_listed_newest_first(self, home_page, logged_in_account):
        first, second = f"first {unique_suffix()}", f"second {unique_suffix()}"
        home_page.publish_post(first)
        home_page.wait_for_flash(home_page.POST_PUBLISHED)
        home_page.publish_post(second)
        home_page.wait_for_flash(home_page.POST_PUBLISHED)

        assert home_page.post_texts()[:2] == [second, first]

    def test_post_of_exactly_140_characters_is_accepted(self, home_page, logged_in_account):
        text = (unique_suffix() + "x" * 140)[:140]
        home_page.publish_post(text)

        home_page.wait_for_flash(home_page.POST_PUBLISHED)
        assert home_page.latest_post_text() == text

    @known_bug("BUG-02", "a line break counts as two characters on the server")
    def test_140_characters_with_a_line_break_are_accepted(
            self, home_page, logged_in_account):
        home_page.publish_post("a" * 69 + "\n" + "b" * 70)

        assert home_page.field_errors() == []

    def test_input_stops_at_140_characters(self, home_page, logged_in_account):
        home_page.write_post("y" * 150)

        assert home_page.post_input_max_length() == 140
        assert len(home_page.post_input_value()) == 140

    def test_empty_post_is_blocked(self, home_page, logged_in_account):
        before = home_page.post_texts()
        home_page.submit_post()

        assert home_page.is_browser_invalid(home_page.POST_INPUT)
        assert home_page.flash_messages() == []
        assert home_page.post_texts() == before

    def test_post_is_visible_on_profile_and_explore(
            self, home_page, profile_page, explore_page, logged_in_account):
        text = f"visible everywhere {unique_suffix()}"
        home_page.publish_post(text)
        home_page.wait_for_flash(home_page.POST_PUBLISHED)

        profile_page.open_for(logged_in_account.username)
        assert profile_page.has_post(text)
        explore_page.open()
        assert explore_page.has_post(text)

    def test_post_text_is_escaped_not_rendered_as_html(self, home_page, logged_in_account):
        text = f"<b>not bold</b> {unique_suffix()}"
        home_page.publish_post(text)
        home_page.wait_for_flash(home_page.POST_PUBLISHED)

        assert home_page.latest_post_text() == text
