"""Account: credentials of a user created for a test."""
from dataclasses import dataclass

from tests.support.data_factory import DEFAULT_PASSWORD, email_for, unique_username


@dataclass(frozen=True)
class Account:
    username: str
    email: str
    password: str = DEFAULT_PASSWORD

    @classmethod
    def generate(cls, prefix="user"):
        username = unique_username(prefix)
        return cls(username=username, email=email_for(username))
