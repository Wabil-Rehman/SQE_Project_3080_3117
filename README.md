# Microblog UI Test Automation (pytest + Selenium + GitHub Actions)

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
Search (Elasticsearch), translation (Microsoft Translator) and background export (Redis) need external services, so they are out of scope.

## Project structure

```
sqe_hafiz/
├── microblog/                     # application under test (upstream, unmodified)
├── tests/
│   ├── conftest.py                # CLI options (--browser, --headed, --base-url) + markers
│   ├── support/                   # shared helpers: test configs, unique test data
│   ├── unit/                      # pytest unit tests, one test class per file
│   │   ├── conftest.py            # fixtures: app, db, make_user, make_post, request_context
│   │   └── test_*.py
│   └── ui/                        # Selenium UI tests, one test class per file
│       ├── conftest.py            # fixtures: live server, browser, driver, accounts, page objects
│       ├── pages/                 # Page Object Model, one page class per file
│       ├── support/               # DriverFactory, LiveServer, HttpSeeder, Account
│       └── test_*.py
├── .github/workflows/tests.yml    # CI: unit job then Selenium job
├── pytest.ini
└── requirements.txt
```

**Conventions** (as required by the instructor):
- Every class is in its own `.py` file.
- Test files are named `test_*.py`, test classes `Test*` and test functions `test_*`.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

You need Google Chrome installed. Selenium Manager downloads the matching driver automatically.

## Running the tests

| Command | What it runs |
|---|---|
| `pytest` | everything (214 tests) |
| `pytest -m unit` | unit tests only (148) |
| `pytest -m ui` | Selenium UI tests only (66) |
| `pytest -m smoke` | critical-path subset |
| `pytest -m ui --headed` | watch the browser while tests run |
| `pytest -m ui --browser edge` | run the UI tests in Edge (`chrome`, `edge`, `firefox`) |
| `pytest --html=reports/report.html --self-contained-html` | HTML report |

By default the UI tests start microblog themselves on `127.0.0.1` with a new, empty SQLite database.
To test an app you started yourself on localhost instead:

```powershell
cd microblog
flask db upgrade
flask run            # http://localhost:5000
# in a second terminal, from the project root:
pytest -m ui --base-url http://localhost:5000
```

When a UI test fails, a screenshot is saved to `reports/screenshots/`.

## Design

### Page Object Model (`tests/ui/pages/`)

| Class | Page |
|---|---|
| `BasePage` | parent class: navbar, flash messages, field errors, explicit-wait helpers |
| `PostFeedPage` | parent of pages that list posts |
| `LoginPage`, `RegisterPage`, `ResetPasswordRequestPage` | authentication pages |
| `HomePage`, `ExplorePage`, `ProfilePage`, `MessagesPage` | post feeds |
| `EditProfilePage`, `SendMessagePage` | forms |
| `NotFoundPage` | 404 page |

- Locators are class attributes, e.g. `LoginPage.USERNAME = (By.ID, "username")`. Tests never use raw locators.
- All element access goes through `WebDriverWait` explicit waits.
- `click()` also waits for the next page to load after a form submit.
- Expected UI messages are constants on the page, e.g. `RegisterPage.USERNAME_TAKEN`.

### Fixtures (setup and cleanup)

- **Unit tests:** every test gets a fresh app and an in-memory database (`app`, `db`). Factories `make_user` and `make_post` create test data.
- **UI tests:**
  - `base_url` starts a live server once per session.
  - `browser` opens one Chrome for the whole run.
  - `driver` gives each test a logged-out, clean browser and takes a screenshot if the test fails.
  - `account` and `other_account` register unique users over HTTP, which is faster than clicking.
  - `logged_in_account` logs in through the real login form.
  - Page fixtures (`login_page`, `home_page`, ...) return ready-to-use page objects.

### What is tested

**Unit tests (148).** Each area covers positive, negative and boundary cases:
- password hashing
- Gravatar avatar URLs
- follow and unfollow logic
- the home timeline query
- JWT password-reset tokens (expired, tampered, forged)
- API tokens
- unread-message counts
- notifications
- the user to/from dict serialisation used by the API
- every WTForms form, including length boundaries 0/1/140/141
- search with Elasticsearch disabled
- auth routes through the Flask test client, including open-redirect protection

**UI tests (66).**
- login (valid, invalid, empty fields, remember-me, `next` redirect)
- logout
- registration (success, duplicate username/email, invalid email, password mismatch)
- creating posts (140-character boundary, empty post, HTML escaping)
- the Explore page and timeline filtering
- follow and unfollow
- edit profile
- private messages and the unread badge
- password-reset request
- access control and 404 pages
- navbar navigation

## Continuous Integration

`.github/workflows/tests.yml` runs on every push, every pull request to `main`, and every merge to `main` (a merge is a push):

1. **Unit tests**: `pytest -m unit`
2. **Selenium UI tests**: headless Chrome, `pytest -m ui`. This only runs if the unit tests pass.

Each job uploads its JUnit XML and HTML report as build artifacts. The UI job also uploads screenshots of any failures.

## Team workflow

The task breakdown and who owns each task are in [docs/ISSUES.md](docs/ISSUES.md).
Each task becomes a GitHub Issue, is built on a feature branch, and is merged into `main` through a reviewed pull request.
