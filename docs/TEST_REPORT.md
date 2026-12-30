# Test report

| | |
|---|---|
| Date | 30 December 2026 |
| Application | microblog, upstream commit `a975ef6` |
| Environment | Ubuntu 24.04, Python 3.12.3, Chrome 159 (headless) |
| Command | `pytest --cov` |
| Duration | 2 minutes 24 seconds |

To repeat the run, follow the setup in the [README](../README.md). Times depend on the computer.

## Results

| Level | Tests | Passed | Known bugs (`xfailed`) | Failed |
|---|---|---|---|---|
| Unit and route | 231 | 222 | 9 | 0 |
| REST API | 42 | 37 | 5 | 0 |
| UI (Selenium) | 76 | 73 | 3 | 0 |
| **Total** | **349** | **332** | **17** | **0** |

The tests without a browser also give the same result on Python 3.11, 3.13 and 3.14.

## Bugs found

The tests show 9 bugs in microblog: 2 of high, 6 of medium and 1 of low severity. The two most serious are:

- **BUG-01:** the Older and Newer links in the inbox do nothing, so users cannot reach their older messages.
- **BUG-03:** login can redirect to another site, which helps an attacker send users to a fake page.

Steps, causes and suggested fixes are in the [defect log](DEFECTS.md).

## Code coverage

All tests together run 86% of the statements and 68% of the branches in `microblog/app` (83% combined).

| Part of the app | Covered | What is missing |
|---|---|---|
| `auth/` (login, registration, password reset) | 100% | |
| `api/` (REST API) | 100% | |
| `errors/` | 100% | |
| `main/routes.py` | 96% | Starting a background export, which needs Redis |
| `main/forms.py` | 95% | Two unused options of the search form |
| `models.py` | 88% | Search index and background tasks |
| `email.py` | 70% | Attachments, which only the export uses |
| `__init__.py` | 60% | Logging that is only set up in production |
| `search.py`, `translate.py` | 50%, 47% | Calls to Elasticsearch and Microsoft Translator |
| `cli.py`, `tasks.py` | 36%, 0% | Translation commands and the background export |

Apart from the two search form options, everything that is missing needs an external service or belongs to deployment, which the [test plan](TEST_PLAN.md) leaves out.

## Do the tests notice when something breaks?

Coverage only shows that code ran, not that a test would notice a mistake. `tools/fault_check.py` therefore breaks the app in 25 ways, one at a time, and runs the unit, route and API tests each time.

**Result: 25 of 25 faults were caught.** The first version of the tests caught 6 of the same 25.

## Known limits

- CI and this run only used Chrome. Edge and Firefox can be selected but were not tested.
- The faults were chosen by hand, so other mistakes may still go unnoticed.
- Load, usability and accessibility were not tested.
