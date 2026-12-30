"""Checks that the test client behaves like separate, real visitors."""


class TestIsolatedClient:

    def test_login_does_not_leak_to_another_visitor(self, app, make_user):
        make_user("john")
        app.test_client().login("john")

        stranger = app.test_client()
        assert stranger.get("/index").status_code == 302

    def test_visitor_who_loses_the_cookie_is_logged_out(self, app, client, logged_in_user):
        assert client.get("/index").status_code == 200

        client.delete_cookie("session", domain=app.config["SERVER_NAME"])
        assert client.get("/index").status_code == 302
