"""UI tests for editing the user's profile (form submission workflow)."""
import pytest

from tests.support.data_factory import unique_suffix, unique_username


class TestEditProfile:

    def test_form_is_prefilled_with_current_username(
            self, edit_profile_page, logged_in_account):
        edit_profile_page.open()

        assert edit_profile_page.heading() == "Edit Profile"
        assert edit_profile_page.username_value() == logged_in_account.username

    @pytest.mark.smoke
    def test_about_me_is_saved_and_shown_on_profile(
            self, edit_profile_page, profile_page, logged_in_account):
        bio = f"I test web apps with Selenium {unique_suffix()}"
        edit_profile_page.open().update(about_me=bio)

        assert edit_profile_page.SAVED in edit_profile_page.wait_for_flash(
            edit_profile_page.SAVED)
        assert edit_profile_page.about_me_value() == bio
        profile_page.open_for(logged_in_account.username)
        assert bio in profile_page.card_text()

    def test_username_can_be_changed(self, edit_profile_page, profile_page, logged_in_account):
        new_name = unique_username("renamed")
        edit_profile_page.open().update(username=new_name)
        edit_profile_page.wait_for_flash(edit_profile_page.SAVED)

        profile_page.go_profile()
        assert profile_page.displayed_username() == new_name

    def test_taken_username_is_rejected(
            self, edit_profile_page, other_account, logged_in_account):
        edit_profile_page.open().update(username=other_account.username)

        assert edit_profile_page.USERNAME_TAKEN in edit_profile_page.field_errors()
        assert edit_profile_page.flash_messages() == []

    def test_about_me_is_limited_to_140_characters(
            self, edit_profile_page, logged_in_account):
        edit_profile_page.open().fill_about_me("z" * 200)

        assert edit_profile_page.about_me_max_length() == 140
        assert len(edit_profile_page.about_me_value()) == 140

    def test_profile_page_link_opens_edit_form(
            self, profile_page, edit_profile_page, logged_in_account):
        profile_page.open_for(logged_in_account.username).go_to_edit_profile()

        assert edit_profile_page.is_at()
