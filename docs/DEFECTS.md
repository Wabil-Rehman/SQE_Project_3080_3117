# Defect log

Bugs found in microblog (upstream commit `a975ef6`). We report them but do not fix them, because the application is not ours and stays unmodified.

Each bug has at least one test that fails until the bug is fixed. These tests carry the `known_bug` marker ([tests/support/known_bug.py](../tests/support/known_bug.py)), so a normal run lists them as `xfailed` and stays green. If someone fixes a bug, its test reports an error as a reminder to remove the marker.

To see the bugs happen, run only these tests as ordinary tests:

```powershell
pytest -m xfail --runxfail
```

| ID | Bug | Severity | Shown by |
|---|---|---|---|
| [BUG-01](#bug-01) | The Older and Newer links in the inbox do nothing | High | `tests/ui/test_pagination.py` |
| [BUG-02](#bug-02) | Text of up to 140 characters is refused if it contains a line break | Medium | `test_post_form.py`, `test_message_form.py`, `test_edit_profile_form.py`, `tests/ui/test_create_post.py` |
| [BUG-03](#bug-03) | Login can redirect to another site | High | `test_auth_routes.py`, `tests/ui/test_login.py` |
| [BUG-04](#bug-04) | A password-reset link can be used more than once | Medium | `test_password_reset_flow.py` |
| [BUG-05](#bug-05) | Usernames longer than the database column are accepted | Medium | `test_registration_form.py` |
| [BUG-06](#bug-06) | A username with a slash has no working profile page | Medium | `test_registration_form.py` |
| [BUG-07](#bug-07) | The API crashes on values of the wrong type | Medium | `api/test_create_user_endpoint.py` |
| [BUG-08](#bug-08) | The API accepts data that the web forms refuse | Medium | `api/test_create_user_endpoint.py`, `api/test_update_user_endpoint.py` |
| [BUG-09](#bug-09) | The same email address can register twice in different case | Low | `test_registration_form.py` |

**Severity:** High means users lose access to their data or are exposed to an attack. Medium means a wrong result, a crash or a weaker security problem. Low means a rare or minor problem.

## BUG-01

**The Older and Newer links in the inbox do nothing**

- **Steps:** Receive 26 messages, open Messages, scroll down and click "Older messages".
- **Expected:** The second page opens and shows the oldest message.
- **Actual:** Nothing happens. The oldest message can only be reached by typing `/messages?page=2`.
- **Cause:** Both links in `app/templates/messages.html` are written as `href="#"`.
- **Suggested fix:** Use `{{ prev_url }}` and `{{ next_url }}`, as the home page does.

## BUG-02

**Text of up to 140 characters is refused if it contains a line break**

- **Steps:** Write a post of exactly 140 characters that includes one line break, then submit it.
- **Expected:** The post is published. The browser shows no error, because it counts 140 characters.
- **Actual:** "Field must be between 1 and 140 characters long."
- **Cause:** Browsers send a line break as two characters (`\r\n`) but count it as one. The server counts both. Posts, messages and "About me" are all affected (`app/main/forms.py`).
- **Suggested fix:** Replace `\r\n` with `\n` in a form filter, before the length is checked.

## BUG-03

**Login can redirect to another site**

- **Steps:** Open `/auth/login?next=http:///evil.example.com/` and log in.
- **Expected:** The home page opens, because `next` points to another site.
- **Actual:** The browser goes to `http://evil.example.com/`. An attacker can use this to send users to a fake page right after a real login.
- **Cause:** `app/auth/routes.py` only checks that `urlsplit(next).netloc` is empty. It is empty for `http:///evil.example.com/` and `https:evil.example.com`, but browsers still treat both as another site.
- **Suggested fix:** Also require that the address starts with `/`.

## BUG-04

**A password-reset link can be used more than once**

- **Steps:** Request a password reset, open the emailed link and set a password. Open the same link again within 10 minutes and set another password.
- **Expected:** The second attempt is refused.
- **Actual:** The password changes again. Anyone who finds the used link in time can take over the account.
- **Cause:** The token in `app/models.py` holds only the user's ID and an expiry time.
- **Suggested fix:** Put part of the current password hash in the token and compare it when the link is opened. The link then stops working as soon as the password changes.

## BUG-05

**Usernames longer than the database column are accepted**

- **Steps:** Register with a username of 65 characters or more.
- **Expected:** The form says that the username is too long.
- **Actual:** The account is created. The column is defined as 64 characters. SQLite ignores that limit, but a database that enforces it, such as PostgreSQL, would raise an error instead.
- **Cause:** `RegistrationForm` and `EditProfileForm` have no length check for the username.
- **Suggested fix:** Add `Length(max=64)` to both.

## BUG-06

**A username with a slash has no working profile page**

- **Steps:** Register as `a/b`, log in and click Profile.
- **Expected:** Either the profile opens, or the name is refused at registration.
- **Actual:** 404 "Not Found".
- **Cause:** The address becomes `/user/a/b`, which does not match the route `/user/<username>`.
- **Suggested fix:** Allow only letters, digits, dots, dashes and underscores in usernames.

## BUG-07

**The API crashes on values of the wrong type**

- **Steps:** Send `{"username": "x", "email": "x@example.com", "password": 123}` to `POST /api/users`.
- **Expected:** Status 400 with a message that says what is wrong.
- **Actual:** Status 500. A `null` username does the same.
- **Cause:** `create_user` in `app/api/users.py` checks that the fields exist, but not what they contain.
- **Suggested fix:** Return 400 unless all three values are text.

## BUG-08

**The API accepts data that the web forms refuse**

- **Steps:** Create a user through the API with the email `not-an-email` or an empty username, or set an "About me" of 141 characters.
- **Expected:** Status 400, because the web forms refuse the same data.
- **Actual:** The data is saved.
- **Cause:** The API does not use the checks in the form classes.
- **Suggested fix:** Validate API data with the same rules as `RegistrationForm` and `EditProfileForm`.

## BUG-09

**The same email address can register twice in different case**

- **Steps:** Register with `john@example.com`, then register again with `JOHN@Example.com`.
- **Expected:** "Please use a different email address."
- **Actual:** Both accounts are created. Mail for both normally arrives in the same inbox.
- **Cause:** The check in `app/auth/forms.py` compares the addresses exactly.
- **Suggested fix:** Compare the addresses in lower case.
