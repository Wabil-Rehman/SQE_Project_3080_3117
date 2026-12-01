"""EditProfilePage: /edit_profile."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class EditProfilePage(BasePage):
    PATH = "/edit_profile"

    USERNAME = (By.ID, "username")
    ABOUT_ME = (By.ID, "about_me")
    SUBMIT = (By.ID, "submit")

    SAVED = "Your changes have been saved."
    USERNAME_TAKEN = "Please use a different username."

    def username_value(self):
        return self.value_of(self.USERNAME)

    def about_me_value(self):
        return self.value_of(self.ABOUT_ME)

    def about_me_max_length(self):
        return int(self.find(self.ABOUT_ME).get_attribute("maxlength"))

    def update(self, username=None, about_me=None):
        if username is not None:
            self.type(self.USERNAME, username)
        if about_me is not None:
            self.type(self.ABOUT_ME, about_me)
        self.click(self.SUBMIT)

    def fill_about_me(self, text):
        self.type(self.ABOUT_ME, text)
        return self
