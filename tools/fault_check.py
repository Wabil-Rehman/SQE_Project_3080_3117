"""Check the tests themselves: break microblog on purpose and see who notices.

For each fault below this script copies the project to a temporary folder,
makes one small change to the copy, runs the unit tests there and reports
whether at least one test failed. It first makes sure that all tests pass
without a fault. The real project is never changed.

    python tools/fault_check.py          # all faults (several minutes)
    python tools/fault_check.py reset    # only faults with "reset" in the name
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
AUTH = "app/auth/routes.py"
MAIN = "app/main/routes.py"
API = "app/api/users.py"
MODELS = "app/models.py"
LOGIN = "@login_required\n"

# (what goes wrong, file in microblog/, original code, broken code)
FAULTS = [
    ("web login accepts any password", AUTH,
     "if user is None or not user.check_password(form.password.data):", "if user is None:"),
    ("logout does nothing", AUTH, "    logout_user()\n", ""),
    ("new account is not saved", AUTH,
     "db.session.add(user)\n        db.session.commit()", "db.session.add(user)"),
    ("redirect check removed from login", AUTH,
     "if not next_page or urlsplit(next_page).netloc != '':", "if not next_page:"),
    ("reset email is never sent", AUTH, "send_password_reset_email(user)", "pass"),
    ("reset password is not saved", AUTH,
     "db.session.commit()\n        flash(_('Your password", "flash(_('Your password"),
    ("reset link stays valid for a year", MODELS, "expires_in=600", "expires_in=31536000"),
    ("API login accepts any password", "app/api/auth.py",
     "if user and user.check_password(password):", "if user:"),
    ("API token stays valid for a year", MODELS, "expires_in=3600", "expires_in=31536000"),
    ("API lets users edit each other", API,
     "    if token_auth.current_user().id != id:\n        abort(403)\n", ""),
    ("API user list is public", API,
     "@bp.route('/users', methods=['GET'])\n@token_auth.login_required\n",
     "@bp.route('/users', methods=['GET'])\n"),
    ("users can follow themselves", MAIN,
     "        if user == current_user:\n            flash(_('You cannot follow yourself!'))\n"
     "            return redirect(url_for('main.user', username=username))\n", ""),
    ("followers count shows following", MODELS,
     "self.followers.select().subquery()", "self.following.select().subquery()"),
    ("home has no link to older posts", MAIN,
     "url_for('main.index', page=posts.next_num)", "None"),
    ("explore has no link to older posts", MAIN,
     "url_for('main.explore', page=posts.next_num)", "None"),
    ("home shows oldest posts first", MODELS,
     ".order_by(Post.timestamp.desc())", ".order_by(Post.timestamp.asc())"),
    ("profile shows oldest posts first", MAIN,
     "user.posts.select().order_by(Post.timestamp.desc())",
     "user.posts.select().order_by(Post.timestamp.asc())"),
    ("inbox shows oldest messages first", MAIN,
     "Message.timestamp.desc()", "Message.timestamp.asc()"),
    ("opening the inbox leaves messages unread", MAIN,
     "    current_user.last_message_read_time = datetime.now(timezone.utc)\n", ""),
    ("no notification for a new message", MAIN,
     "        user.add_notification('unread_message_count',\n"
     "                              user.unread_message_count())\n", ""),
    ("anyone can open the send-message page", MAIN,
     "@bp.route('/send_message/<recipient>', methods=['GET', 'POST'])\n" + LOGIN,
     "@bp.route('/send_message/<recipient>', methods=['GET', 'POST'])\n"),
    ("anyone can use the translate service", MAIN,
     "@bp.route('/translate', methods=['POST'])\n" + LOGIN,
     "@bp.route('/translate', methods=['POST'])\n"),
    ("last seen time never changes", MAIN,
     "        current_user.last_seen = datetime.now(timezone.utc)\n", ""),
    ("post language is never detected", MAIN, "detect(form.post.data)", "''"),
    ("posts of 141 characters are accepted", "app/main/forms.py",
     "post = TextAreaField(_l('Say something'), validators=[\n"
     "        DataRequired(), Length(min=1, max=140)])",
     "post = TextAreaField(_l('Say something'), validators=[\n"
     "        DataRequired(), Length(min=1, max=141)])"),
]


def tests_pass(file=None, original="", broken=""):
    """Run the unit tests on a copy of the project, changed if a file is given."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "project"
        shutil.copytree(PROJECT, copy, ignore=shutil.ignore_patterns(
            ".git", ".venv", "venv", "reports", "__pycache__", "*.db"))
        if file:
            source = copy / "microblog" / file
            code = source.read_text(encoding="utf-8")
            if code.count(original) != 1:
                raise ValueError(f"The code to change was not found exactly once in {file}")
            source.write_text(code.replace(original, broken), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-m", "unit", "-x", "-q", "-p", "no:cacheprovider"],
            cwd=copy, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode not in (0, 1):
            raise RuntimeError(f"pytest could not run (exit code {result.returncode})")
        return result.returncode == 0


def main():
    wanted = sys.argv[1] if len(sys.argv) > 1 else ""
    faults = [fault for fault in FAULTS if wanted.lower() in fault[0].lower()]
    if not tests_pass():
        print("The unit tests already fail without any fault. Fix that first.")
        return 1
    caught = 0
    for name, *change in faults:
        noticed = not tests_pass(*change)
        caught += noticed
        print(f"{'caught' if noticed else 'MISSED'}  {name}", flush=True)
    print(f"\n{caught} of {len(faults)} faults caught")
    return 0 if caught == len(faults) else 1


if __name__ == "__main__":
    sys.exit(main())
