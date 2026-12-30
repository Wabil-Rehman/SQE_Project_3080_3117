"""known_bug: marks a test that shows a bug listed in docs/DEFECTS.md."""
import pytest


def known_bug(bug_id, summary):
    """The test is expected to fail until the bug is fixed in microblog.

    * raises=AssertionError: any other error still counts as a real failure.
    * strict=True: once the bug is fixed the run fails, as a reminder to
      remove this marker.
    """
    return pytest.mark.xfail(reason=f"{bug_id}: {summary}",
                             raises=AssertionError, strict=True)
