"""ResetPasswordRequestPage: /auth/reset_password_request."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class ResetPasswordRequestPage(BasePage):
    PATH = "/auth/reset_password_request"

    EMAIL = (By.ID, "email")
    SUBMIT = (By.ID, "submit")

    INSTRUCTIONS_SENT = "Check your email for the instructions to reset your password"
    INVALID_EMAIL = "Invalid email address."

    def request_reset(self, email):
        self.type(self.EMAIL, email)
        self.click(self.SUBMIT)
