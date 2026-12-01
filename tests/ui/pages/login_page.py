"""LoginPage: /auth/login."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/auth/login"

    USERNAME = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    REMEMBER_ME = (By.ID, "remember_me")
    SUBMIT = (By.ID, "submit")
    REGISTER_LINK = (By.LINK_TEXT, "Click to Register!")
    RESET_PASSWORD_LINK = (By.LINK_TEXT, "Click to Reset It")

    INVALID_CREDENTIALS = "Invalid username or password"
    LOGIN_REQUIRED = "Please log in to access this page."

    def enter_username(self, username):
        self.type(self.USERNAME, username)
        return self

    def enter_password(self, password):
        self.type(self.PASSWORD, password)
        return self

    def set_remember_me(self, remember=True):
        checkbox = self.find(self.REMEMBER_ME)
        if checkbox.is_selected() != remember:
            checkbox.click()
        return self

    def submit(self):
        self.click(self.SUBMIT)

    def login(self, username, password, remember_me=False):
        """Fill in and submit the form. The outcome is checked by the test."""
        self.enter_username(username)
        self.enter_password(password)
        if remember_me:
            self.set_remember_me(True)
        self.submit()

    def login_as(self, account, remember_me=False):
        self.login(account.username, account.password, remember_me)

    def go_to_register(self):
        self.click(self.REGISTER_LINK)

    def go_to_reset_password(self):
        self.click(self.RESET_PASSWORD_LINK)
