"""Route tests for the post feeds: order and pagination (25 posts per page)."""
from datetime import datetime, timedelta, timezone

import pytest

from tests.support.html import page_link, post_texts

ALL_FEEDS = pytest.mark.parametrize(
    "path", ["/index", "/explore", "/user/john"], ids=["home", "explore", "profile"])


@pytest.fixture
def write_posts(logged_in_user, make_post):
    """Factory: posts numbered from 1 (oldest), one minute apart."""

    def _write_posts(count):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for number in range(1, count + 1):
            make_post(logged_in_user, f"post {number}", start + timedelta(minutes=number))

    return _write_posts


class TestFeedRoutes:

    @ALL_FEEDS
    def test_newest_post_comes_first(self, client, write_posts, path):
        write_posts(3)
        assert post_texts(client.get(path)) == ["post 3", "post 2", "post 1"]

    @ALL_FEEDS
    def test_25_posts_fit_on_one_page(self, client, write_posts, path):
        write_posts(25)
        page = client.get(path)
        assert len(post_texts(page)) == 25
        assert page_link(page, "Older posts") is None

    @ALL_FEEDS
    def test_post_26_starts_a_second_page(self, client, write_posts, path):
        write_posts(26)
        first = client.get(path)
        assert len(post_texts(first)) == 25

        second = client.get(page_link(first, "Older posts"))
        assert post_texts(second) == ["post 1"]

        back = client.get(page_link(second, "Newer posts"))
        assert post_texts(back) == post_texts(first)

    @ALL_FEEDS
    def test_page_after_the_last_one_is_empty(self, client, write_posts, path):
        write_posts(1)
        response = client.get(path, query_string={"page": 99})
        assert response.status_code == 200
        assert post_texts(response) == []

    def test_page_that_is_not_a_number_shows_the_first_page(self, client, write_posts):
        write_posts(1)
        response = client.get("/index", query_string={"page": "abc"})
        assert post_texts(response) == ["post 1"]
