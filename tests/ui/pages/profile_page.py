"""ProfilePage: /user/<username> - profile card, follow buttons, user's posts."""
import re

from selenium.webdriver.common.by import By

from tests.ui.pages.post_feed_page import PostFeedPage


class ProfilePage(PostFeedPage):
    PATH = "/user/"

    PROFILE_CARD = (By.CSS_SELECTOR, "table.table-hover td:nth-of-type(2)")
    FOLLOW_BUTTON = (By.CSS_SELECTOR, "input[type='submit'][value='Follow']")
    UNFOLLOW_BUTTON = (By.CSS_SELECTOR, "input[type='submit'][value='Unfollow']")
    EDIT_PROFILE_LINK = (By.LINK_TEXT, "Edit your profile")
    SEND_MESSAGE_LINK = (By.LINK_TEXT, "Send private message")

    def open_for(self, username):
        return self.open(self.PATH + username)

    def displayed_username(self):
        # Heading text is "User: <username>"
        return self.heading().split(":", 1)[1].strip()

    def card_text(self):
        return self.text_of(self.PROFILE_CARD)

    def _counts(self):
        match = re.search(r"(\d+) followers?, (\d+) following", self.card_text())
        return (int(match.group(1)), int(match.group(2))) if match else (None, None)

    def followers_count(self):
        return self._counts()[0]

    def following_count(self):
        return self._counts()[1]

    def can_follow(self):
        return self.is_visible(self.FOLLOW_BUTTON, timeout=1)

    def can_unfollow(self):
        return self.is_visible(self.UNFOLLOW_BUTTON, timeout=1)

    def follow(self):
        self.click(self.FOLLOW_BUTTON)

    def unfollow(self):
        self.click(self.UNFOLLOW_BUTTON)

    def has_edit_profile_link(self):
        return self.is_visible(self.EDIT_PROFILE_LINK, timeout=1)

    def go_to_edit_profile(self):
        self.click(self.EDIT_PROFILE_LINK)

    def go_to_send_message(self):
        self.click(self.SEND_MESSAGE_LINK)
