"""ImmediateThread: stand-in for the thread microblog uses to send email."""


class ImmediateThread:
    """Runs its target at once, so a test never has to wait for the email."""

    def __init__(self, target, args=()):
        self._target = target
        self._args = args

    def start(self):
        self._target(*self._args)
