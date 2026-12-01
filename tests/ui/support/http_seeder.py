"""HttpSeeder: prepares test data through the app's own HTTP forms.

Setting up preconditions (accounts, posts, follows) over plain HTTP is much
faster than clicking through the browser, and it works the same against the
built-in live server or any externally running microblog (--base-url).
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

    def _post_form(self, session, form_path, data, action_path=None):
        data = {**data, "csrf_token": self._csrf(session, form_path)}
        response = session.post(self._url(action_path or form_path), data=data,
                                timeout=15)
        response.raise_for_status()
        return response

    def register(self, account):
        with requests.Session() as session:
            response = self._post_form(session, "/auth/register", {
                "username": account.username, "email": account.email,
                "password": account.password, "password2": account.password,
            })
        if "registered user" not in response.text:
            raise RuntimeError(f"Could not register {account.username}")
        return account

    def logged_in_session(self, account):
        session = requests.Session()
        response = self._post_form(session, "/auth/login", {
            "username": account.username, "password": account.password})
        if "Logout" not in response.text:
            session.close()
            raise RuntimeError(f"Could not log in as {account.username}")
        return session

    def create_post(self, account, body):
        with self.logged_in_session(account) as session:
            self._post_form(session, "/index", {"post": body})
        return body

    def follow(self, follower, followed):
        with self.logged_in_session(follower) as session:
            self._post_form(session, f"/user/{followed.username}", {},
                            action_path=f"/follow/{followed.username}")

    def send_message(self, sender, recipient, body):
        with self.logged_in_session(sender) as session:
            self._post_form(session, f"/send_message/{recipient.username}",
                            {"message": body})
