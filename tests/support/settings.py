"""Configuration used to run microblog in the unit tests.

It subclasses the application's own ``Config`` so every setting the app
expects is present, and only overrides what the tests need to control.
"""
from config import Config


class UnitTestConfig(Config):
    """In-memory database, no CSRF, no external services."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    WTF_CSRF_ENABLED = False
    ELASTICSEARCH_URL = None
    MS_TRANSLATOR_KEY = None
    MAIL_SUPPRESS_SEND = True
    SECRET_KEY = "unit-test-secret-key-at-least-32-bytes-long"
    SERVER_NAME = "localhost.test"
