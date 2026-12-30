"""BasePage: behaviour shared by every microblog page (navbar, flashes, waits)."""
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    """Parent of all page objects.

    Sub-classes set ``PATH`` and add their own locators. Single elements are
    read through explicit waits. Lists are read once the page has finished
    loading, because an empty list is a valid answer.
    """

    PATH = "/"
    DEFAULT_TIMEOUT = 10
    NAVIGATION_TIMEOUT = 3
    LIVE_UPDATE_TIMEOUT = 15   # the page asks the server for news every 10 s

    # Locators present on every page (base.html)
    HEADING = (By.TAG_NAME, "h1")
    FLASH_MESSAGES = (By.CSS_SELECTOR, "div.alert.alert-info")
    FIELD_ERRORS = (By.CSS_SELECTOR, ".invalid-feedback")
    NAV_BRAND = (By.CSS_SELECTOR, "a.navbar-brand")
    NAV_HOME = (By.LINK_TEXT, "Home")
    NAV_EXPLORE = (By.LINK_TEXT, "Explore")
    NAV_LOGIN = (By.LINK_TEXT, "Login")
    NAV_LOGOUT = (By.LINK_TEXT, "Logout")
    NAV_PROFILE = (By.LINK_TEXT, "Profile")
    NAV_MESSAGES = (By.PARTIAL_LINK_TEXT, "Messages")
    UNREAD_BADGE = (By.ID, "message_count")

    def __init__(self, driver, base_url, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    # ----- navigation -------------------------------------------------
    def url_for(self, path=None):
        return self.base_url + (self.PATH if path is None else path)

    def open(self, path=None):
        self.driver.get(self.url_for(path))
        self.wait_for_page_ready()
        return self

    def wait_for_page_ready(self):
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete")
        return self

    @property
    def current_url(self):
        return self.driver.current_url

    @property
    def title(self):
        return self.driver.title

    def wait_for_url_contains(self, fragment):
        self.wait.until(EC.url_contains(fragment))
        return self

    def is_at(self, path=None):
        """True when the browser is on this page's path (ignoring query)."""
        expected = self.PATH if path is None else path
        current = self.current_url.split("?")[0].split("#")[0]
        return current.rstrip("/").endswith(expected.rstrip("/")) or (
            expected == "/" and current.rstrip("/") == self.base_url)

    # ----- element helpers (explicit waits) ---------------------------
    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        self.wait_for_page_ready()
        return self.driver.find_elements(*locator)

    def click(self, locator):
        """Click an element and, if that starts a page load, wait for it.

        Waiting for the old <html> element to go stale avoids reading the
        previous page right after a form submit. Clicks that do not navigate
        (e.g. a submit blocked by HTML5 validation) just time out quietly.
        """
        old_page = self.driver.find_element(By.TAG_NAME, "html")
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.scroll_to(element)
        element.click()
        try:
            WebDriverWait(self.driver, self.NAVIGATION_TIMEOUT).until(
                lambda _driver: self._is_detached(old_page))
        except TimeoutException:
            pass
        self.wait_for_page_ready()

    def scroll_to(self, element):
        """Jump to an element. Bootstrap scrolls smoothly, and a click that
        lands while the page is still moving misses its target."""
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});", element)

    @staticmethod
    def _is_detached(element):
        """True once `element` no longer belongs to the current document.

        Chrome can report this either as StaleElementReferenceException or
        as a generic "Node ... does not belong to the document" error, so any
        WebDriverException here means the old page is gone.
        """
        try:
            element.tag_name
            return False
        except WebDriverException:
            return True

    def type(self, locator, text, clear=True):
        element = self.find(locator)
        if clear:
            element.clear()
        if text:
            element.send_keys(text)
        return element

    def text_of(self, locator):
        return self.find(locator).text.strip()

    def value_of(self, locator):
        return self.find(locator).get_attribute("value")

    def is_visible(self, locator, timeout=2):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def is_browser_invalid(self, locator):
        """True when HTML5 validation (e.g. `required`) blocks the field."""
        element = self.find(locator)
        return self.driver.execute_script(
            "return arguments[0].validity.valid === false;", element)

    # ----- common page content ----------------------------------------
    def heading(self):
        return self.text_of(self.HEADING)

    def flash_messages(self):
        return [el.text.strip() for el in self.find_all(self.FLASH_MESSAGES)]

    def wait_for_flash(self, expected_text):
        self.wait.until(EC.text_to_be_present_in_element(
            self.FLASH_MESSAGES, expected_text))
        return self.flash_messages()

    def field_errors(self):
        return [el.text.strip() for el in self.find_all(self.FIELD_ERRORS)]

    def unread_message_count(self):
        """Number on the red Messages badge (0 when the badge is hidden)."""
        badges = self.find_all(self.UNREAD_BADGE)
        if not badges or not badges[0].is_displayed():
            return 0
        return int(badges[0].text.strip())

    def wait_for_unread_count(self, expected):
        """Wait until the badge shows `expected` without reloading the page."""
        WebDriverWait(self.driver, self.LIVE_UPDATE_TIMEOUT).until(
            lambda _driver: self.unread_message_count() == expected,
            f"The Messages badge never showed {expected}")

    def is_logged_in(self):
        return self.is_visible(self.NAV_LOGOUT, timeout=1)

    # ----- navbar actions ---------------------------------------------
    def go_home(self):
        self.click(self.NAV_HOME)

    def go_explore(self):
        self.click(self.NAV_EXPLORE)

    def go_profile(self):
        self.click(self.NAV_PROFILE)

    def go_messages(self):
        self.click(self.NAV_MESSAGES)

    def go_login(self):
        self.click(self.NAV_LOGIN)

    def logout(self):
        self.click(self.NAV_LOGOUT)
