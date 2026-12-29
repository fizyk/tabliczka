"""The limits a parent sets for one operation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class OperationLimits:
    """The largest number of one operation's questions.

    ``largest_number`` is ``None`` for the operation's own default.
    """

    largest_number: int | None = None
