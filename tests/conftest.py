"""Root conftest: options and hooks shared by unit and UI tests."""
import pytest


def pytest_addoption(parser):
    group = parser.getgroup("microblog", "microblog test framework options")
    group.addoption(
        "--browser",
        action="store",
        default="chrome",
        choices=("chrome", "edge", "firefox"),
        help="Browser used by the Selenium UI tests (default: chrome).",
    )
    group.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Show the browser window instead of running headless.",
    )
    group.addoption(
        "--base-url",
        action="store",
        default=None,
        help=(
            "URL of an already running microblog server, e.g. "
            "http://localhost:5000. If omitted, the tests start their own "
            "server on localhost with a fresh database."
        ),
    )


def pytest_collection_modifyitems(config, items):
    """Mark tests by folder so `pytest -m unit`, `-m api` and `-m ui` work."""
    for item in items:
        path = item.nodeid.replace("\\", "/")
        if path.startswith("tests/unit/"):
            item.add_marker(pytest.mark.unit)
            if path.startswith("tests/unit/api/"):
                item.add_marker(pytest.mark.api)
        elif path.startswith("tests/ui/"):
            item.add_marker(pytest.mark.ui)
