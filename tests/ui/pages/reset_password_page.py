"""ResetPasswordPage: /auth/reset_password/<token>, opened from the email."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class ResetPasswordPage(BasePage):
    PATH = "/auth/reset_password/"

    PASSWORD = (By.ID, "password")
    REPEAT_PASSWORD = (By.ID, "password2")
    SUBMIT = (By.ID, "submit")

    PASSWORD_CHANGED = "Your password has been reset."

    def open_link(self, link):
        self.driver.get(link)
        return self.wait_for_page_ready()

    def set_password(self, password):
        self.type(self.PASSWORD, password)
        self.type(self.REPEAT_PASSWORD, password)
        self.click(self.SUBMIT)
