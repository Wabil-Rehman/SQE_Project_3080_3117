"""Password reset from start to finish: request, email, link, new password."""
import re
import time

import jwt
import pytest

from app import mail
from tests.support.data_factory import DEFAULT_PASSWORD
from tests.support.immediate_thread import ImmediateThread
from tests.support.known_bug import known_bug

REQUEST_PAGE = "/auth/reset_password_request"


@pytest.fixture
def outbox(app, monkeypatch):
    """The emails microblog sends during the test. Nothing is really sent."""
    monkeypatch.setattr("app.email.Thread", ImmediateThread)
    with mail.record_messages() as messages:
        yield messages


def link_in(email):
    return re.search(r"/auth/reset_password/\S+", email.body).group()


def new_password(password, repeat=None):
    return {"password": password, "password2": repeat or password}


def can_log_in(client, username, password):
    return client.login(username, password).headers["Location"].endswith("/index")


class TestPasswordResetFlow:

    def test_request_emails_one_link_to_the_user(self, client, outbox, make_user):
        make_user("john")
        client.post(REQUEST_PAGE, data={"email": "john@example.com"})

        assert [email.recipients for email in outbox] == [["john@example.com"]]
        assert outbox[0].subject == "[Microblog] Reset Your Password"
        assert client.get(link_in(outbox[0])).status_code == 200

    def test_unknown_address_gets_no_email(self, client, outbox):
        client.post(REQUEST_PAGE, data={"email": "ghost@example.com"})
        assert outbox == []

    def test_emailed_link_sets_a_new_password(self, client, outbox, make_user):
        make_user("john")
        client.post(REQUEST_PAGE, data={"email": "john@example.com"})
        client.post(link_in(outbox[0]), data=new_password("brand-new"))

        assert not can_log_in(client, "john", DEFAULT_PASSWORD)
        assert can_log_in(client, "john", "brand-new")

    def test_mismatched_passwords_change_nothing(self, client, make_user):
        token = make_user("john").get_reset_password_token()
        client.post(f"/auth/reset_password/{token}", data=new_password("one", "two"))
        assert can_log_in(client, "john", DEFAULT_PASSWORD)

    def test_link_is_valid_for_ten_minutes(self, make_user):
        token = make_user("john").get_reset_password_token()
        expires = jwt.decode(token, options={"verify_signature": False})["exp"]
        assert expires - time.time() == pytest.approx(600, abs=5)

    @known_bug("BUG-04", "a password-reset link can be used more than once")
    def test_link_works_only_once(self, client, make_user):
        token = make_user("john").get_reset_password_token()
        client.post(f"/auth/reset_password/{token}", data=new_password("first"))
        client.post(f"/auth/reset_password/{token}", data=new_password("second"))
        assert can_log_in(client, "john", "first")
