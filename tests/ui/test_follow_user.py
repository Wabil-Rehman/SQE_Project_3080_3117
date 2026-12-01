"""UI tests for following and unfollowing other users."""
import pytest


class TestFollowUser:

    @pytest.mark.smoke
    def test_follow_updates_button_message_and_count(
            self, profile_page, other_account, logged_in_account):
        profile_page.open_for(other_account.username)
        assert profile_page.followers_count() == 0
        assert profile_page.can_follow()

        profile_page.follow()

        assert f"You are following {other_account.username}!" in \
            profile_page.wait_for_flash("You are following")
        assert profile_page.followers_count() == 1
        assert profile_page.can_unfollow()

    def test_unfollow_reverts_the_follow(
            self, seeder, profile_page, other_account, logged_in_account):
        seeder.follow(logged_in_account, other_account)
        profile_page.open_for(other_account.username)
        assert profile_page.can_unfollow()

        profile_page.unfollow()

        assert f"You are not following {other_account.username}." in \
            profile_page.wait_for_flash("You are not following")
        assert profile_page.followers_count() == 0
        assert profile_page.can_follow()

    def test_following_count_shown_on_own_profile(
            self, profile_page, other_account, logged_in_account):
        profile_page.open_for(other_account.username)
        profile_page.follow()
        profile_page.wait_for_flash("You are following")

        profile_page.open_for(logged_in_account.username)
        assert profile_page.following_count() == 1

    def test_own_profile_has_no_follow_button(self, profile_page, logged_in_account):
        profile_page.open_for(logged_in_account.username)

        assert not profile_page.can_follow()
        assert not profile_page.can_unfollow()
        assert profile_page.has_edit_profile_link()
