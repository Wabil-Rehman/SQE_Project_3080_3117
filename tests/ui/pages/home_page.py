"""HomePage: /index - greeting, new-post form and the followed-users timeline."""
from selenium.webdriver.common.by import By

from tests.ui.pages.post_feed_page import PostFeedPage


class HomePage(PostFeedPage):
    PATH = "/index"

    POST_INPUT = (By.ID, "post")
    SUBMIT = (By.ID, "submit")

    POST_PUBLISHED = "Your post is now live!"

    def greeting(self):
        return self.heading()

    def write_post(self, text):
        self.type(self.POST_INPUT, text)
        return self

    def submit_post(self):
        self.click(self.SUBMIT)

    def publish_post(self, text):
        self.write_post(text)
        self.submit_post()

    def post_input_value(self):
        return self.value_of(self.POST_INPUT)

    def post_input_max_length(self):
        return int(self.find(self.POST_INPUT).get_attribute("maxlength"))
