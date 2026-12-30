"""Outbox: reads the emails sent by the built-in live server."""
import re
import time

RESET_LINK = re.compile(r"http\S+/auth/reset_password/\S+")


class Outbox:

    def __init__(self, messages):
        self._messages = messages

    def reset_link_for(self, address, timeout=10):
        """Wait for the password-reset email (sent in the background) and
        return the link in it."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for message in self._messages:
                if message.recipients == [address]:
                    return RESET_LINK.search(message.body).group()
            time.sleep(0.1)
        raise TimeoutError(f"No email for {address} within {timeout} seconds")
