"""PostFeedPage: shared behaviour of pages that list posts (_post.html)."""
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from tests.ui.pages.base_page import BasePage


class PostFeedPage(BasePage):
    """Base class for Home, Explore, Profile and Messages pages."""

    POST_BODIES = (By.CSS_SELECTOR, "span[id^='post']")
    POST_AUTHORS = (By.CSS_SELECTOR, "a.user_popup")
    NEWER_LINK = (By.PARTIAL_LINK_TEXT, "Newer")
    OLDER_LINK = (By.PARTIAL_LINK_TEXT, "Older")
    PROFILE_CARD_POPUP = (By.CSS_SELECTOR, ".popover-body")

    def post_texts(self):
        return [el.text.strip() for el in self.find_all(self.POST_BODIES)]

    def post_authors(self):
        return [el.text.strip() for el in self.find_all(self.POST_AUTHORS)]

    def latest_post_text(self):
        texts = self.post_texts()
        return texts[0] if texts else None

    def has_post(self, text):
        return text in self.post_texts()

    def show_older(self):
        self.click(self.OLDER_LINK)

    def show_newer(self):
        self.click(self.NEWER_LINK)

    @staticmethod
    def author_link(username):
        return (By.XPATH, f"//a[contains(@class,'user_popup') and "
                          f"normalize-space()='{username}']")

    def open_author_profile(self, username):
        self.click(self.author_link(username))

    def bootstrap_is_loaded(self):
        """Bootstrap comes from a CDN, so the profile card needs the internet."""
        return self.driver.execute_script("return typeof bootstrap !== 'undefined';")

    def hover_over_author(self, username):
        author = self.find(self.author_link(username))
        self.scroll_to(author)
        ActionChains(self.driver).move_to_element(author).perform()

    def profile_card_text(self):
        self.wait.until(EC.text_to_be_present_in_element(
            self.PROFILE_CARD_POPUP, "followers"))
        return self.text_of(self.PROFILE_CARD_POPUP)
