"""MessagesPage: /messages - private messages received by the current user."""
from tests.ui.pages.post_feed_page import PostFeedPage


class MessagesPage(PostFeedPage):
    PATH = "/messages"

    def message_texts(self):
        return self.post_texts()

    def senders(self):
        return self.post_authors()
