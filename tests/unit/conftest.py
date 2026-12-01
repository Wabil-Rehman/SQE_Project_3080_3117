"""Fixtures shared by all unit tests.

Every test gets a brand-new application and an empty in-memory database,
so tests are fully isolated and can run in any order.
"""
import pytest

from app import create_app, db as _db
from app.models import User, Post
from tests.support.settings import UnitTestConfig
from tests.support.data_factory import DEFAULT_PASSWORD


@pytest.fixture
def app():
    application = create_app(UnitTestConfig)
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def request_context(app):
    """Some code (forms, url_for) needs an active request."""
    with app.test_request_context():
        yield


@pytest.fixture
def make_user(db):
    """Factory: create and commit a user. Usage: make_user("john")."""

    def _make_user(username, email=None, password=DEFAULT_PASSWORD):
        user = User(username=username, email=email or f"{username}@example.com")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    return _make_user


@pytest.fixture
def make_post(db):
    """Factory: create and commit a post for a user."""

    def _make_post(author, body, timestamp=None):
        post = Post(body=body, author=author)
        if timestamp is not None:
            post.timestamp = timestamp
        db.session.add(post)
        db.session.commit()
        return post

    return _make_post
