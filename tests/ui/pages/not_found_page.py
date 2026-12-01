"""NotFoundPage: the custom 404 error page."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class NotFoundPage(BasePage):
    BACK_LINK = (By.LINK_TEXT, "Back")

    HEADING_TEXT = "Not Found"

    def is_displayed(self):
        return self.heading() == self.HEADING_TEXT

    def go_back_home(self):
        self.click(self.BACK_LINK)
