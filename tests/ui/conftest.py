"""Fixtures for the Selenium UI tests.

Setup and cleanup that every UI test needs lives here:
  * base_url         - starts microblog on localhost with a fresh database
  * browser          - one browser window shared by the whole run
  * driver           - that browser, logged out and clean for each test
  * seeder           - creates test data over HTTP
  * account / logged_in_account - ready-made users
  * outbox           - emails sent by the live server
  * page fixtures    - page objects bound to the driver and base_url
"""
import os
from pathlib import Path

import pytest

from tests.support.ui_settings import UITestConfig
from tests.ui.pages.edit_profile_page import EditProfilePage
from tests.ui.pages.explore_page import ExplorePage
from tests.ui.pages.home_page import HomePage
from tests.ui.pages.login_page import LoginPage
from tests.ui.pages.messages_page import MessagesPage
from tests.ui.pages.profile_page import ProfilePage
from tests.ui.pages.register_page import RegisterPage
from tests.ui.pages.reset_password_page import ResetPasswordPage
from tests.ui.pages.reset_password_request_page import ResetPasswordRequestPage
from tests.ui.pages.send_message_page import SendMessagePage
from tests.ui.support.account import Account
from tests.ui.support.driver_factory import DriverFactory
from tests.ui.support.http_seeder import HttpSeeder
from tests.ui.support.live_server import LiveServer
from tests.ui.support.outbox import Outbox

SCREENSHOT_DIR = Path(__file__).resolve().parents[2] / "reports" / "screenshots"


# ---------------------------------------------------------------- server
@pytest.fixture(scope="session")
def base_url(request, tmp_path_factory):
    external = request.config.getoption("--base-url")
    if external:
        yield external.rstrip("/")
        return

    from app import create_app, db

    database = tmp_path_factory.mktemp("microblog") / "ui-tests.db"
    app = create_app(UITestConfig(database))
    with app.app_context():
        db.create_all()

    server = LiveServer(app).start()
    yield server.url
    server.stop()


# ---------------------------------------------------------------- browser
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Store each phase's result on the test so fixtures can see failures."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(scope="session")
def browser(request):
    """One real browser for the whole run (starting Chrome is slow)."""
    name = request.config.getoption("--browser")
    headless = not request.config.getoption("--headed") or bool(os.getenv("CI"))
    web_driver = DriverFactory.create(name, headless=headless)
    yield web_driver
    web_driver.quit()


@pytest.fixture
def driver(request, browser, base_url):
    """Per-test browser state: every test starts logged out on a blank page.

    Cookies are wiped after each test so no session leaks between tests, and
    a screenshot is saved to reports/screenshots/ when a test or its setup
    (for example the login) fails.
    """
    browser.get(base_url + "/auth/login")
    browser.delete_all_cookies()
    yield browser

    reports = [getattr(request.node, name, None) for name in ("rep_setup", "rep_call")]
    if any(report is not None and report.failed for report in reports):
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_"
                            for c in request.node.nodeid)
        browser.save_screenshot(str(SCREENSHOT_DIR / f"{safe_name}.png"))
    browser.delete_all_cookies()
    browser.get("about:blank")


# ---------------------------------------------------------------- data
@pytest.fixture(scope="session")
def seeder(base_url):
    return HttpSeeder(base_url)


@pytest.fixture
def account(seeder):
    """A freshly registered user (not logged in)."""
    return seeder.register(Account.generate("ui"))


@pytest.fixture
def other_account(seeder):
    """A second registered user, e.g. someone to follow or message."""
    return seeder.register(Account.generate("other"))


@pytest.fixture
def logged_in_account(account, login_page):
    """A registered user who is logged in through the real login form."""
    login_page.open().login_as(account)
    HomePage(login_page.driver, login_page.base_url).wait_for_url_contains("/index")
    return account


@pytest.fixture
def outbox(request, base_url):
    """Emails sent by the built-in server. An external server's are unreadable."""
    if request.config.getoption("--base-url"):
        pytest.skip("Reading emails needs the built-in server")
    from app import mail

    with mail.record_messages() as messages:
        yield Outbox(messages)


# ---------------------------------------------------------------- pages
@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def register_page(driver, base_url):
    return RegisterPage(driver, base_url)


@pytest.fixture
def home_page(driver, base_url):
    return HomePage(driver, base_url)


@pytest.fixture
def explore_page(driver, base_url):
    return ExplorePage(driver, base_url)


@pytest.fixture
def profile_page(driver, base_url):
    return ProfilePage(driver, base_url)


@pytest.fixture
def edit_profile_page(driver, base_url):
    return EditProfilePage(driver, base_url)


@pytest.fixture
def reset_password_request_page(driver, base_url):
    return ResetPasswordRequestPage(driver, base_url)


@pytest.fixture
def reset_password_page(driver, base_url):
    return ResetPasswordPage(driver, base_url)


@pytest.fixture
def send_message_page(driver, base_url):
    return SendMessagePage(driver, base_url)


@pytest.fixture
def messages_page(driver, base_url):
    return MessagesPage(driver, base_url)
