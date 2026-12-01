"""ExplorePage: /explore - every user's posts, newest first."""
from tests.ui.pages.post_feed_page import PostFeedPage


class ExplorePage(PostFeedPage):
    PATH = "/explore"
