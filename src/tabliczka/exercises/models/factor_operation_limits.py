"""The limits a parent sets for one operation with factors."""

from dataclasses import dataclass

from tabliczka.exercises.models.operation_limits import OperationLimits


@dataclass(frozen=True)
class FactorOperationLimits(OperationLimits):
    """The largest number and the largest factor of one operation's questions.

    ``largest_factor`` is ``None`` for no limit beyond the largest number.
    """

    largest_factor: int | None = None
