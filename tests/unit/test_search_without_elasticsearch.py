"""Unit tests for search helpers when Elasticsearch is not configured.

The app is designed to keep working without Elasticsearch: indexing becomes a
no-op and searches return no results instead of crashing.
"""
from app.models import Post
from app.search import add_to_index, query_index, remove_from_index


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
