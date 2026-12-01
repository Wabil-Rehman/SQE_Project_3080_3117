"""SendMessagePage: /send_message/<recipient>."""
from selenium.webdriver.common.by import By

from tests.ui.pages.base_page import BasePage


class SendMessagePage(BasePage):
    PATH = "/send_message/"

    MESSAGE = (By.ID, "message")
    SUBMIT = (By.ID, "submit")

    SENT = "Your message has been sent."

    def open_for(self, recipient):
        return self.open(self.PATH + recipient)

    def write_message(self, text):
        self.type(self.MESSAGE, text)
        return self

    def submit(self):
        self.click(self.SUBMIT)

    def send(self, text):
        self.write_message(text)
        self.submit()
