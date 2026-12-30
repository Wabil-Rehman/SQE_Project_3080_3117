"""Every page outside /auth must send an anonymous visitor to the login page."""
import pytest

PAGES = [
    "/", "/index", "/explore", "/user/john", "/user/john/popup", "/edit_profile",
    "/search", "/send_message/john", "/messages", "/notifications", "/export_posts",
]
ACTIONS = ["/follow/john", "/unfollow/john", "/translate"]


class TestLoginRequired:

    @pytest.mark.parametrize("path", PAGES)
    def test_anonymous_visitor_cannot_open_page(self, client, make_user, path):
        make_user("john")
        response = client.get(path)
        assert response.status_code == 302
        assert "/auth/login?next=" in response.headers["Location"]

    @pytest.mark.parametrize("path", ACTIONS)
    def test_anonymous_visitor_cannot_use_action(self, client, make_user, path):
        make_user("john")
        response = client.post(path)
        assert response.status_code == 302
        assert "/auth/login?next=" in response.headers["Location"]

    def test_no_page_is_missing_from_this_file(self, app):
        """Fails when a page is added to microblog but not to the lists above."""
        urls = app.url_map.bind("localhost.test")
        checked = {urls.match(path)[0] for path in PAGES}
        checked |= {urls.match(path, method="POST")[0] for path in ACTIONS}
        existing = {rule.endpoint for rule in app.url_map.iter_rules()
                    if rule.endpoint.startswith("main.")}
        assert checked == existing
