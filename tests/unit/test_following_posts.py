"""Unit tests for User.following_posts (the home page timeline query)."""
from datetime import datetime, timedelta, timezone


class TestFollowingPosts:

    def test_timeline_of_four_users(self, db, make_user, make_post):
        john, susan = make_user("john"), make_user("susan")
        mary, david = make_user("mary"), make_user("david")
        now = datetime.now(timezone.utc)
        p1 = make_post(john, "post from john", now + timedelta(seconds=1))
        p2 = make_post(susan, "post from susan", now + timedelta(seconds=4))
        p3 = make_post(mary, "post from mary", now + timedelta(seconds=3))
        p4 = make_post(david, "post from david", now + timedelta(seconds=2))

        john.follow(susan)
        john.follow(david)
        susan.follow(mary)
        mary.follow(david)
        db.session.commit()

        assert db.session.scalars(john.following_posts()).all() == [p2, p4, p1]
        assert db.session.scalars(susan.following_posts()).all() == [p2, p3]
        assert db.session.scalars(mary.following_posts()).all() == [p3, p4]
        assert db.session.scalars(david.following_posts()).all() == [p4]

    def test_user_without_posts_or_follows_has_empty_timeline(self, db, make_user):
        john = make_user("john")
        assert db.session.scalars(john.following_posts()).all() == []

    def test_own_posts_appear_in_timeline(self, db, make_user, make_post):
        john = make_user("john")
        post = make_post(john, "hello")
        assert db.session.scalars(john.following_posts()).all() == [post]

    def test_posts_of_unfollowed_users_are_hidden(self, db, make_user, make_post):
        john, susan = make_user("john"), make_user("susan")
        make_post(susan, "secret")
        assert db.session.scalars(john.following_posts()).all() == []

    def test_unfollowing_removes_posts_from_timeline(self, db, make_user, make_post):
        john, susan = make_user("john"), make_user("susan")
        make_post(susan, "hi")
        john.follow(susan)
        db.session.commit()
        assert len(db.session.scalars(john.following_posts()).all()) == 1

        john.unfollow(susan)
        db.session.commit()
        assert db.session.scalars(john.following_posts()).all() == []

    def test_timeline_is_ordered_newest_first(self, db, make_user, make_post):
        john = make_user("john")
        now = datetime.now(timezone.utc)
        old = make_post(john, "old", now - timedelta(days=1))
        new = make_post(john, "new", now)
        middle = make_post(john, "middle", now - timedelta(hours=1))
        assert db.session.scalars(john.following_posts()).all() == [new, middle, old]

    def test_post_shared_by_many_followers_appears_once(self, db, make_user, make_post):
        john, susan, mary = make_user("john"), make_user("susan"), make_user("mary")
        post = make_post(susan, "popular")
        john.follow(susan)
        mary.follow(susan)
        db.session.commit()
        assert db.session.scalars(john.following_posts()).all() == [post]
