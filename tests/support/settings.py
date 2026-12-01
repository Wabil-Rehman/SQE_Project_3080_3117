"""Configuration classes used to run microblog under test.

They subclass the application's own ``Config`` so every setting the app
expects is present, and only override what the tests need to control.
"""
from config import Config


class UnitTestConfig(Config):
    """In-memory database, no CSRF, no external services."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    WTF_CSRF_ENABLED = False
    ELASTICSEARCH_URL = None
    MAIL_SUPPRESS_SEND = True
    SECRET_KEY = "unit-test-secret-key-at-least-32-bytes-long"
    SERVER_NAME = "localhost.test"


def make_ui_test_config(database_path):
    """Build a config for the live server used by the Selenium tests.

    CSRF stays enabled so the browser exercises the real forms; the database
    is a throw-away SQLite file so every test run starts clean.
    """

    class UITestConfig(Config):
        TESTING = True
        SQLALCHEMY_DATABASE_URI = "sqlite:///" + str(database_path)
        ELASTICSEARCH_URL = None
        MAIL_SUPPRESS_SEND = True
        SECRET_KEY = "ui-test-secret-key-at-least-32-bytes-long!!"
        SERVER_NAME = None

    return UITestConfig
