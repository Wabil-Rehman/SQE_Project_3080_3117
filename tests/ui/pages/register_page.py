"""RegisterPage: /auth/register."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class RegisterPage(BasePage):
    PATH = "/auth/register"

    USERNAME = (By.ID, "username")
    EMAIL = (By.ID, "email")
    PASSWORD = (By.ID, "password")
    REPEAT_PASSWORD = (By.ID, "password2")
    SUBMIT = (By.ID, "submit")

    SUCCESS = "Congratulations, you are now a registered user!"
    USERNAME_TAKEN = "Please use a different username."
    EMAIL_TAKEN = "Please use a different email address."
    INVALID_EMAIL = "Invalid email address."
    PASSWORD_MISMATCH = "Field must be equal to password."

    def register(self, username, email, password, repeat_password=None):
        self.type(self.USERNAME, username)
        self.type(self.EMAIL, email)
        self.type(self.PASSWORD, password)
        self.type(self.REPEAT_PASSWORD,
                  password if repeat_password is None else repeat_password)
        self.click(self.SUBMIT)
