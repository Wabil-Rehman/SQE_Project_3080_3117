"""Unit tests for search helpers when Elasticsearch is not configured.

The app is designed to keep working without Elasticsearch: indexing becomes a
no-op and searches return no results instead of crashing.
"""
from app.models import Post
from app.search import add_to_index, query_index, remove_from_index
from tests.support.html import post_texts


class TestSearchWithoutElasticsearch:

    def test_elasticsearch_client_is_disabled(self, app):
        assert app.elasticsearch is None

    def test_query_index_returns_empty_result(self, app):
        assert query_index("post", "anything", 1, 25) == ([], 0)

    def test_add_and_remove_index_are_noops(self, make_user, make_post):
        post = make_post(make_user("john"), "indexed?")
        assert add_to_index("post", post) is None
        assert remove_from_index("post", post) is None

    def test_post_search_returns_no_results(self, make_user, make_post):
        make_post(make_user("john"), "hello world")
        results, total = Post.search("hello", 1, 25)
        assert (results, total) == ([], 0)

    def test_search_page_opens_without_results(self, client, logged_in_user, make_post):
        make_post(logged_in_user, "hello world")
        page = client.get("/search?q=hello")
        assert "<h1>Search Results</h1>" in page.text
        assert post_texts(page) == []

    def test_empty_search_leads_to_explore(self, client, logged_in_user):
        response = client.get("/search?q=")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/explore")
