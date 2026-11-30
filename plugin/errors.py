# -*- coding: utf-8 -*-


class SpotifastError(Exception):
    """Base error for Spotifast integration failures."""


class ExecutableNotFound(SpotifastError):
    """The Spotifast executable could not be resolved."""


class NotRunning(SpotifastError):
    """A control verb ran while Spotifast was not running."""


class CommandTimeout(SpotifastError):
    """A Spotifast process exceeded its timeout."""


class CommandFailed(SpotifastError):
    """Spotifast exited with an error other than not-running."""


class ParseError(SpotifastError):
    """Spotifast output could not be interpreted."""


class InvalidArgument(SpotifastError):
    """The user query contained an invalid argument."""
