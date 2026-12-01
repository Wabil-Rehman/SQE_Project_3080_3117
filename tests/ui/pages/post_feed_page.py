"""PostFeedPage: shared behaviour of pages that list posts (_post.html)."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class PostFeedPage(BasePage):
    """Base class for Home, Explore, Profile and Messages pages."""

    POST_ROWS = (By.CSS_SELECTOR, "table.table-hover")
    POST_BODIES = (By.CSS_SELECTOR, "span[id^='post']")
    POST_AUTHORS = (By.CSS_SELECTOR, "a.user_popup")
    NEWER_LINK = (By.PARTIAL_LINK_TEXT, "Newer")
    OLDER_LINK = (By.PARTIAL_LINK_TEXT, "Older")

    def post_texts(self):
        return [el.text.strip() for el in self.find_all(self.POST_BODIES)]

    def post_authors(self):
        return [el.text.strip() for el in self.find_all(self.POST_AUTHORS)]

    def latest_post_text(self):
        texts = self.post_texts()
        return texts[0] if texts else None

    def has_post(self, text):
        return text in self.post_texts()

    def open_author_profile(self, username):
        self.click((By.XPATH, f"//a[contains(@class,'user_popup') and "
                              f"normalize-space()='{username}']"))
