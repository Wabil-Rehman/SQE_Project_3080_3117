"""Unit tests for following / unfollowing users."""


class TestFollow:

    def test_new_user_follows_nobody(self, db, make_user):
        john = make_user("john")
        assert db.session.scalars(john.following.select()).all() == []
        assert john.following_count() == 0
        assert john.followers_count() == 0

    def test_follow_creates_relationship_both_ways(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        john.follow(susan)
        db.session.commit()

        assert john.is_following(susan) is True
        assert john.following_count() == 1
        assert susan.followers_count() == 1
        assert db.session.scalars(susan.followers.select()).one().username == "john"

    def test_following_is_one_directional(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        john.follow(susan)
        db.session.commit()

        assert susan.is_following(john) is False
        assert susan.following_count() == 0

    def test_following_twice_does_not_duplicate(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        john.follow(susan)
        john.follow(susan)
        db.session.commit()

        assert john.following_count() == 1
        assert susan.followers_count() == 1

    def test_unfollow_removes_relationship(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        john.follow(susan)
        db.session.commit()
        john.unfollow(susan)
        db.session.commit()

        assert john.is_following(susan) is False
        assert john.following_count() == 0
        assert susan.followers_count() == 0

    def test_unfollow_when_not_following_is_harmless(self, db, make_user):
        john, susan = make_user("john"), make_user("susan")
        john.unfollow(susan)
        db.session.commit()

        assert john.is_following(susan) is False
        assert john.following_count() == 0

    def test_counts_with_multiple_followers(self, db, make_user):
        star = make_user("star")
        fans = [make_user(f"fan{i}") for i in range(5)]
        for fan in fans:
            fan.follow(star)
        db.session.commit()

        assert star.followers_count() == 5
        assert all(fan.following_count() == 1 for fan in fans)
