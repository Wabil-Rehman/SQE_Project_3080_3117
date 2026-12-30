"""HttpSeeder: prepares test data through the app's own HTTP forms.

Setting up preconditions (accounts, posts, follows) over plain HTTP is much
faster than clicking through the browser, and it works the same against the
built-in live server or any externally running microblog (--base-url).

Every step checks the app's confirmation message. A step that fails stops the
test, so a test can never pass on data that was not created.
"""
import re

import requests

CSRF_PATTERN = re.compile(r'id="csrf_token"[^>]*value="([^"]+)"')


class HttpSeeder:

    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def _url(self, path):
        return self.base_url + path

    def _csrf(self, session, path):
        response = session.get(self._url(path), timeout=15)
        response.raise_for_status()
        match = CSRF_PATTERN.search(response.text)
        if not match:
            raise RuntimeError(f"No CSRF token found on {path}")
        return match.group(1)

    def _post_form(self, session, form_path, data, expected, action_path=None):
        """Submit a form and make sure the next page shows `expected`."""
        path = action_path or form_path
        data = {**data, "csrf_token": self._csrf(session, form_path)}
        response = session.post(self._url(path), data=data, timeout=15)
        response.raise_for_status()
        if expected not in response.text:
            raise RuntimeError(f"Test setup failed: {path} did not show '{expected}'")

    def register(self, account):
        with requests.Session() as session:
            self._post_form(session, "/auth/register", {
                "username": account.username, "email": account.email,
                "password": account.password, "password2": account.password,
            }, expected="you are now a registered user!")
        return account

    def logged_in_session(self, account):
        session = requests.Session()
        self._post_form(session, "/auth/login", {
            "username": account.username, "password": account.password,
        }, expected="Logout")
        return session

    def create_posts(self, account, bodies):
        with self.logged_in_session(account) as session:
            for body in bodies:
                self._post_form(session, "/index", {"post": body},
                                expected="Your post is now live!")
        return bodies

    def create_post(self, account, body):
        return self.create_posts(account, [body])[0]

    def follow(self, follower, followed):
        with self.logged_in_session(follower) as session:
            self._post_form(session, f"/user/{followed.username}", {},
                            expected=f"You are following {followed.username}!",
                            action_path=f"/follow/{followed.username}")

    def send_messages(self, sender, recipient, bodies):
        with self.logged_in_session(sender) as session:
            for body in bodies:
                self._post_form(session, f"/send_message/{recipient.username}",
                                {"message": body},
                                expected="Your message has been sent.")
        return bodies

    def send_message(self, sender, recipient, body):
        return self.send_messages(sender, recipient, [body])[0]
