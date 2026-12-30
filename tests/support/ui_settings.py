"""Configuration used to run microblog for the Selenium tests."""
from config import Config


class UITestConfig(Config):
    """Config for the live server.

    CSRF stays enabled so the browser exercises the real forms; the database
    is a throw-away SQLite file so every test run starts clean.
    """

    TESTING = True
    ELASTICSEARCH_URL = None
    MS_TRANSLATOR_KEY = None
    MAIL_SUPPRESS_SEND = True
    SECRET_KEY = "ui-test-secret-key-at-least-32-bytes-long!!"
    SERVER_NAME = None

    def __init__(self, database_path):
        self.SQLALCHEMY_DATABASE_URI = f"sqlite:///{database_path}"
