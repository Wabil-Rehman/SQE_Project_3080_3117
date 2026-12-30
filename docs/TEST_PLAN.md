# Test plan

## 1. Purpose

Check that the microblog application does what its users expect, find its bugs, and make sure that later changes do not break it.

## 2. Scope

**Tested:** registration, login, logout, password reset, posts and feeds, following, profiles, private messages, live notifications, the REST API, access control and error pages.

**Not tested**, because they need external services:

- search results from Elasticsearch (we only test that search works without it)
- translations from Microsoft Translator (we only test the message shown without a key)
- exporting posts in the background, which needs a Redis server
- real delivery of email (we check the email that the app creates)

The logging used in production and the command-line tools for translators belong to deployment, so they are not tested either. Load, usability and accessibility testing are also outside this project.

## 3. Test levels

| Level | Tools | What it checks | Tests | Run with |
|---|---|---|---|---|
| Unit | pytest | Models and forms on their own | 147 | `pytest -m unit` |
| Route | pytest, Flask test client | Pages and redirects, without a browser | 84 | `pytest -m unit` |
| API | pytest, Flask test client | All 8 REST endpoints | 42 | `pytest -m api` |
| UI | Selenium, Chrome | Whole user journeys in a real browser | 76 | `pytest -m ui` |

`pytest -m unit` runs everything that needs no browser: the unit, route and API tests.

## 4. Test design techniques

| Technique | Example in this project |
|---|---|
| Boundary values | Posts of 0, 1, 139, 140 and 141 characters; feeds of 25 and 26 posts; API page sizes of 99, 100 and 101 |
| Equivalence classes | Valid, empty and badly formed email addresses; wrong password, unknown user and no credentials |
| State transitions | Follow and unfollow; unread and read messages; new, used and expired password-reset links |
| Error guessing | Line breaks in posts, unusual `next` addresses after login, wrong types sent to the API |
| Access control table | Every page is opened without logging in. The test also fails if a new page is missing from the list. |
| Fault injection | `tools/fault_check.py` breaks the app on purpose to see whether the tests notice |

## 5. Requirements and the tests that cover them

Files are in `tests/unit/` and `tests/ui/`.

| ID | The user can... | Unit, route and API tests | UI tests | Known bugs |
|---|---|---|---|---|
| R1 | register an account | `test_registration_form`, `test_auth_routes` | `test_registration` | BUG-05, 06, 09 |
| R2 | log in and out | `test_login_form`, `test_password_hashing`, `test_auth_routes` | `test_login`, `test_logout` | BUG-03 |
| R3 | reset a forgotten password | `test_reset_password_token`, `test_reset_password_forms`, `test_password_reset_flow` | `test_reset_password_request`, `test_reset_password` | BUG-04 |
| R4 | write posts and read feeds | `test_post_form`, `test_post_model`, `test_post_language`, `test_following_posts`, `test_feed_routes` | `test_create_post`, `test_explore`, `test_pagination` | BUG-02 |
| R5 | follow and unfollow others | `test_follow`, `test_follow_routes` | `test_follow_user` | |
| R6 | view and edit a profile | `test_avatar`, `test_edit_profile_form`, `test_profile_routes` | `test_edit_profile`, `test_explore` | BUG-02 |
| R7 | send and read private messages | `test_message_form`, `test_message_routes`, `test_unread_message_count`, `test_notifications` | `test_private_messages`, `test_pagination` | BUG-01, 02 |
| R8 | use the REST API | `test_api_token`, `test_user_serialization`, everything in `api/` | | BUG-07, 08 |
| R9 | see private pages only when logged in | `test_login_required` | `test_access_control` | |
| R10 | find their way, also after an error | `test_error_pages`, `test_search_without_elasticsearch` | `test_navigation`, `test_access_control` | |

Two files check the test framework itself: `test_isolated_client` and `test_http_seeder`.

## 6. Environment

- Python 3.12 in CI, also checked on 3.11, 3.13 and 3.14, with the exact versions in `requirements.txt`
- Google Chrome for the UI tests; `--browser edge` and `--browser firefox` are options, but CI only runs Chrome
- A new, empty SQLite database for every unit test and for every UI test run
- An internet connection for the UI tests, because microblog loads Bootstrap from a CDN

## 7. When to start and when to stop

**Start** when the packages are installed and `pytest -m smoke` passes.

**Stop** when:

- all tests pass or are listed as known bugs
- every bug found is in [DEFECTS.md](DEFECTS.md) with a test that shows it
- the unit, route and API tests cover at least 75% of the app (CI enforces this)
- `tools/fault_check.py` reports no missed fault

## 8. Risks

| Risk | What we do about it |
|---|---|
| UI tests fail at random because a page is slow | Explicit waits instead of fixed pauses |
| Tests influence each other | Fresh database per unit test, new users per UI test, cookies cleared after each test |
| A test passes although its setup failed | `HttpSeeder` checks every setup step and stops the test if one fails |
| A new package version breaks the tests | Exact versions in `requirements.txt` |

## 9. Deliverables

The test code, this plan, the [defect log](DEFECTS.md), the [test report](TEST_REPORT.md) and the GitHub Actions workflow.
