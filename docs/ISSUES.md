# Task breakdown

Each task in the first round has an owner and its own branch.

- **HMA:** Hafiz Muhammad Ahmed (3080)
- **WR:** Wabil Rehman (3117)

| # | Issue title | Owner | Branch | Files |
|---|---|---|---|---|
| 1 | Set up repo, app under test and pytest config | HMA | `setup/project` | `microblog/`, `pytest.ini`, `requirements.txt`, `.gitignore`, `tests/conftest.py`, `tests/support/` |
| 2 | Unit-test fixtures (app, db, factories) | HMA | `unit/fixtures` | `tests/unit/conftest.py` |
| 3 | Unit tests: password hashing, avatar, post model | HMA | `unit/user-model` | `test_password_hashing.py`, `test_avatar.py`, `test_post_model.py` |
| 4 | Unit tests: follow logic and timeline query | WR | `unit/follow-timeline` | `test_follow.py`, `test_following_posts.py` |
| 5 | Unit tests: reset-password and API tokens | HMA | `unit/tokens` | `test_reset_password_token.py`, `test_api_token.py` |
| 6 | Unit tests: messages, notifications, serialisation, search | WR | `unit/messages-api` | `test_unread_message_count.py`, `test_notifications.py`, `test_user_serialization.py`, `test_search_without_elasticsearch.py` |
| 7 | Unit tests: form validation (boundary values) | WR | `unit/forms` | `test_registration_form.py`, `test_login_form.py`, `test_post_form.py`, `test_message_form.py`, `test_edit_profile_form.py`, `test_reset_password_forms.py` |
| 8 | Route tests with the Flask test client | WR | `unit/auth-routes` | `test_auth_routes.py` |
| 9 | Selenium infrastructure: driver factory, live server, seeder, fixtures | HMA | `ui/infrastructure` | `tests/ui/conftest.py`, `tests/ui/support/` |
| 10 | Page objects: BasePage, PostFeedPage, auth pages | HMA | `ui/pages-auth` | `base_page.py`, `post_feed_page.py`, `login_page.py`, `register_page.py`, `reset_password_request_page.py`, `not_found_page.py` |
| 11 | Page objects: home, explore, profile, edit, messages | WR | `ui/pages-main` | `home_page.py`, `explore_page.py`, `profile_page.py`, `edit_profile_page.py`, `send_message_page.py`, `messages_page.py` |
| 12 | UI tests: login, logout, registration, reset password | HMA | `ui/auth-tests` | `test_login.py`, `test_logout.py`, `test_registration.py`, `test_reset_password_request.py` |
| 13 | UI tests: posts, explore, follow | WR | `ui/post-tests` | `test_create_post.py`, `test_explore.py`, `test_follow_user.py` |
| 14 | UI tests: edit profile, messages, access control, navigation | WR | `ui/profile-tests` | `test_edit_profile.py`, `test_private_messages.py`, `test_access_control.py`, `test_navigation.py` |
| 15 | GitHub Actions CI workflow | HMA | `ci/github-actions` | `.github/workflows/tests.yml` |
| 16 | Project documentation | WR | `docs/readme` | `README.md`, `docs/ISSUES.md` |

**Merge order used:** 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 10 → 11 → 9 → 13 → 15 → 16, then 12 and 14 through pull requests.
Task 1 was committed directly to `main`, and the branches before 12 and 14 were merged locally.
The page objects (10, 11) come before the UI fixtures (9) because the UI `conftest.py` imports them.
CI (15) is merged as soon as both unit and UI tests exist, so later pull requests are checked by GitHub Actions.

## Second round

These tasks close the gaps found in a review of the first version. They were committed together, straight to `main`. The owners are still to be agreed.

| # | Task | Owner | Files |
|---|---|---|---|
| 17 | Make the test framework stricter: isolated requests, checked setup steps, screenshots when setup fails | | `tests/support/isolated_client.py`, `tests/support/settings.py`, `tests/support/ui_settings.py`, `tests/unit/conftest.py`, `tests/ui/conftest.py`, `tests/ui/support/http_seeder.py`, `base_page.py`, `test_isolated_client.py`, `test_http_seeder.py` |
| 18 | REST API tests | | `tests/unit/api/`, `tests/conftest.py`, `pytest.ini` |
| 19 | Route tests: password reset, feeds, messages, follow, profile, access control, errors | | `test_password_reset_flow.py`, `test_feed_routes.py`, `test_message_routes.py`, `test_follow_routes.py`, `test_profile_routes.py`, `test_login_required.py`, `test_error_pages.py`, `test_post_language.py`, `test_search_without_elasticsearch.py`, `tests/support/html.py`, `tests/support/immediate_thread.py` |
| 20 | UI tests: pagination, whole password reset, live badge, profile card | | `test_pagination.py`, `test_reset_password.py`, `test_private_messages.py`, `test_explore.py`, `reset_password_page.py`, `post_feed_page.py`, `outbox.py` |
| 21 | Known-bug tests and defect log | | `docs/DEFECTS.md`, `tests/support/known_bug.py`, form, login and post tests |
| 22 | Fault check, test plan and test report | | `tools/fault_check.py`, `docs/TEST_PLAN.md`, `docs/TEST_REPORT.md`, `README.md` |
| 23 | Coverage, exact package versions and current actions in CI | | `.github/workflows/tests.yml`, `requirements.txt`, `.coveragerc`, `.gitignore`, `.gitattributes` |
