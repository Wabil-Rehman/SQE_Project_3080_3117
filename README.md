# Microblog UI Test Automation (pytest + Selenium + GitHub Actions)

[![Tests](https://github.com/Wabil-Rehman/SQE_Project_3080_3117/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Wabil-Rehman/SQE_Project_3080_3117/actions/workflows/tests.yml)

Software Quality Engineering project.

| Member | Roll no. |
|---|---|
| Hafiz Muhammad Ahmed | 3080 |
| Wabil Rehman | 3117 |

## Application under test

**Microblog** by Miguel Grinberg: <https://github.com/miguelgrinberg/microblog> (MIT licence).
It is a small Twitter-like Flask app built for the *Flask Mega-Tutorial* (2024 edition).
Users can register, log in, write posts, follow other users, edit their profile and send private messages.

The app source is copied unchanged into [`microblog/`](microblog), taken from upstream commit `a975ef6`.
We did **not** write the application. This project only adds tests around it.
Search results (Elasticsearch), translation (Microsoft Translator) and background export (Redis) need external services, so they are out of scope.

## Results

| | |
|---|---|
| Tests | 349: 273 without a browser (42 of them for the REST API) and 76 in a real browser |
| Outcome | 332 pass, 17 fail on purpose because they show known bugs |
| Bugs found in microblog | 9, all in the [defect log](docs/DEFECTS.md) |
| Code coverage | 86% of statements and 68% of branches |

More detail: [test plan](docs/TEST_PLAN.md) · [test report](docs/TEST_REPORT.md) · [defect log](docs/DEFECTS.md)

## Project structure

```
SQE_Project_3080_3117/
├── microblog/                     # application under test (upstream, unmodified)
├── tests/
│   ├── conftest.py                # CLI options (--browser, --headed, --base-url) + markers
│   ├── support/                   # shared helpers: test configs, test data, isolated client, known bugs
│   ├── unit/                      # everything without a browser, one test class per file
│   │   ├── conftest.py            # fixtures: app, db, make_user, make_post, client, logged_in_user
│   │   ├── test_*.py
│   │   └── api/                   # REST API tests
│   └── ui/                        # Selenium UI tests, one test class per file
│       ├── conftest.py            # fixtures: live server, browser, driver, accounts, page objects
│       ├── pages/                 # Page Object Model, one page class per file
│       ├── support/               # DriverFactory, LiveServer, HttpSeeder, Outbox, Account
│       └── test_*.py
├── docs/                          # test plan, test report, defect log, task list
├── tools/fault_check.py           # breaks the app on purpose to check the tests
├── .github/workflows/tests.yml    # CI: unit job then Selenium job
├── .coveragerc
├── pytest.ini
└── requirements.txt
```

**Conventions** (as required by the instructor):
- Every class is in its own `.py` file.
- Test files are named `test_*.py`, test classes `Test*` and test functions `test_*`.

## Setup (Windows PowerShell)

```powershell
git clone https://github.com/Wabil-Rehman/SQE_Project_3080_3117.git
cd SQE_Project_3080_3117
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

You need Git, Python 3.11 or newer, Google Chrome and an internet connection (microblog loads Bootstrap from a CDN).
Selenium Manager downloads the matching driver automatically.

## Running the tests

| Command | What it runs |
|---|---|
| `pytest` | everything (349 tests) |
| `pytest -m unit` | everything without a browser (273) |
| `pytest -m api` | REST API tests only (42, part of the 273) |
| `pytest -m ui` | Selenium UI tests only (76) |
| `pytest -m smoke` | critical-path subset (7) |
| `pytest -m xfail --runxfail` | only the known-bug tests, so you can see the bugs (17 failures expected) |
| `pytest -m ui --headed` | watch the browser while tests run |
| `pytest -m ui --browser edge` | use another browser: `chrome` (default), `edge` or `firefox`. CI only runs Chrome. |
| `pytest -m unit --cov --cov-report=html` | coverage report in `htmlcov/index.html` |
| `pytest --html=reports/report.html --self-contained-html` | HTML report |
| `python tools/fault_check.py` | break the app in 25 ways and check that the tests notice (several minutes) |

`xfailed` in the output means "failed as expected": the test shows a bug from the [defect log](docs/DEFECTS.md).

By default the UI tests start microblog themselves on `127.0.0.1` with a new, empty SQLite database.
To test an app you started yourself on localhost instead:

```powershell
cd microblog
flask db upgrade
flask run            # http://localhost:5000
# in a second terminal, from the project root:
pytest -m ui --base-url http://localhost:5000
```

The test that reads the password-reset email is then skipped, and the accounts created by the tests stay in your database.

When a UI test or its setup fails, a screenshot is saved to `reports/screenshots/`.

## Design

### Page Object Model (`tests/ui/pages/`)

| Class | Page |
|---|---|
| `BasePage` | parent class: navbar, flash messages, field errors, explicit-wait helpers |
| `PostFeedPage` | parent of pages that list posts |
| `LoginPage`, `RegisterPage`, `ResetPasswordRequestPage`, `ResetPasswordPage` | authentication pages |
| `HomePage`, `ExplorePage`, `ProfilePage`, `MessagesPage` | post feeds |
| `EditProfilePage`, `SendMessagePage` | forms |
| `NotFoundPage` | 404 page |

- Locators are class attributes, e.g. `LoginPage.USERNAME = (By.ID, "username")`. Tests never use raw locators.
- Single elements are read through `WebDriverWait` explicit waits. Lists (posts, messages, errors) are read once the page has finished loading, because an empty list is a valid answer.
- `click()` also waits for the next page to load after a form submit.
- Expected UI messages are constants on the page, e.g. `RegisterPage.USERNAME_TAKEN`.

### Fixtures (setup and cleanup)

- **Unit, route and API tests:**
  - Every test gets a fresh app and an in-memory database (`app`, `db`). Factories `make_user` and `make_post` create test data.
  - `client` is a visitor who is not logged in, and `logged_in_user` logs that visitor in as john. Each request runs in its own context (`IsolatedClient`), so nothing leaks from one request into the next.
- **UI tests:**
  - `base_url` starts a live server once per session.
  - `browser` opens one Chrome for the whole run.
  - `driver` gives each test a logged-out, clean browser and takes a screenshot if the test or its setup fails.
  - `account` and `other_account` register unique users over HTTP, which is faster than clicking. `HttpSeeder` checks that every setup step worked.
  - `outbox` reads the emails sent by the live server.
  - `logged_in_account` logs in through the real login form.
  - Page fixtures (`login_page`, `home_page`, ...) return ready-to-use page objects.

### What is tested

**Unit and route tests (231).** Each area covers positive, negative and boundary cases:
- password hashing
- Gravatar avatar URLs
- follow and unfollow logic
- the home timeline query
- JWT password-reset tokens (expired, tampered, forged)
- API tokens
- unread-message counts and live notifications
- the user to/from dict serialisation used by the API
- every WTForms form, including length boundaries 0/1/140/141
- search with Elasticsearch disabled
- login, registration and the redirect after login
- the whole password reset, including the email that is sent
- order and pagination of every feed (25 and 26 posts)
- following, private messages, profile cards and post languages
- login required on every page
- error pages for browsers and for programs

**REST API tests (42).** All 8 endpoints: tokens, reading, creating and changing users, access rights, pagination and invalid data.

**UI tests (76).**
- login (valid, invalid, empty fields, remember-me, `next` redirect)
- logout
- registration (success, duplicate username/email, invalid email, password mismatch)
- creating posts (140-character boundary, empty post, HTML escaping)
- the Explore page, timeline filtering and the card shown when hovering over an author
- the Older and Newer links
- follow and unfollow
- edit profile
- private messages and the unread badge, which also updates without a reload
- the whole password reset, from the request to the new login
- access control and 404 pages
- navbar navigation

## Continuous Integration

`.github/workflows/tests.yml` runs on every push, every pull request to `main`, and every merge to `main` (a merge is a push):

1. **Unit, route and API tests**: `pytest -m unit` with coverage. The job fails if coverage drops below 75%.
2. **Selenium UI tests**: headless Chrome, `pytest -m ui`. This only runs if the first job passes.

Each job uploads its JUnit XML and HTML report as build artifacts. The first job also uploads the coverage report, and the UI job uploads screenshots of any failures.

## Team workflow

The task breakdown and who owns each task are in [docs/ISSUES.md](docs/ISSUES.md).
Tasks 2 to 16 each had a feature branch. Tasks 12 and 14 were merged into `main` through pull requests in our first repository (`mahmed379/microblog-test-automation`), and the other branches were merged locally.
Tasks 17 to 23 were committed straight to `main`.
