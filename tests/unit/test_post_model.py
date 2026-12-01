"""Unit tests for the Post model and User.posts_count."""
from datetime import datetime, timezone

from app.models import Post


class TestPostModel:

    def test_post_gets_timestamp_automatically(self, make_user, make_post):
        before = datetime.now(timezone.utc).replace(tzinfo=None)
        post = make_post(make_user("john"), "hello")
        assert post.timestamp is not None
        assert post.timestamp.replace(tzinfo=None) >= before.replace(microsecond=0)

    def test_post_belongs_to_author(self, make_user, make_post):
        john = make_user("john")
        post = make_post(john, "hello")
        assert post.author == john
        assert post.user_id == john.id

    def test_repr_shows_body(self):
        assert repr(Post(body="hi there")) == "<Post hi there>"

    def test_posts_count_starts_at_zero(self, make_user):
        assert make_user("john").posts_count() == 0

    def test_posts_count_only_counts_own_posts(self, make_user, make_post):
        john, susan = make_user("john"), make_user("susan")
        for i in range(3):
            make_post(john, f"john {i}")
        make_post(susan, "susan")
        assert john.posts_count() == 3
        assert susan.posts_count() == 1

    def test_user_repr_shows_username(self, make_user):
        assert repr(make_user("john")) == "<User john>"
