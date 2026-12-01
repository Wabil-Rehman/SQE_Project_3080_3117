"""DriverFactory: creates a configured Selenium WebDriver for a browser name.

Selenium Manager (bundled with Selenium 4) downloads the matching driver
binary automatically, so no chromedriver setup is needed.
"""
from selenium import webdriver

WINDOW_WIDTH = 1400   # wide enough that the Bootstrap navbar is expanded
WINDOW_HEIGHT = 1000


class DriverFactory:

    SUPPORTED = ("chrome", "edge", "firefox")

    @classmethod
    def create(cls, browser="chrome", headless=True):
        browser = browser.lower()
        if browser not in cls.SUPPORTED:
            raise ValueError(f"Unsupported browser '{browser}'. "
                             f"Choose one of {cls.SUPPORTED}.")
        driver = getattr(cls, f"_{browser}")(headless)
        driver.set_window_size(WINDOW_WIDTH, WINDOW_HEIGHT)
        driver.set_page_load_timeout(30)
        return driver

    @staticmethod
    def _chromium_arguments(options, headless):
        if headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={WINDOW_WIDTH},{WINDOW_HEIGHT}")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--lang=en-US")
        # Keep the browser's password manager from popping up dialogs.
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
            "intl.accept_languages": "en-US,en",
        })
        return options

    @classmethod
    def _chrome(cls, headless):
        options = cls._chromium_arguments(webdriver.ChromeOptions(), headless)
        return webdriver.Chrome(options=options)

    @classmethod
    def _edge(cls, headless):
        options = cls._chromium_arguments(webdriver.EdgeOptions(), headless)
        return webdriver.Edge(options=options)

    @staticmethod
    def _firefox(headless):
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        options.set_preference("intl.accept_languages", "en-US, en")
        return webdriver.Firefox(options=options)
