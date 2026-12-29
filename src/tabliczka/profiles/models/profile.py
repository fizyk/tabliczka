"""The learner's name and drill, kept between runs."""

from dataclasses import dataclass

from tabliczka.exercises.models import OperationLimits


@dataclass(frozen=True)
class Profile:
    """The learner's name and the drill: operations, their limits and questions.

    ``operation_limits`` holds the limits of each chosen operation by its id,
    and ``question_count`` is ``None`` for no limit.
    """

    name: str
    operation_limits: dict[str, OperationLimits]
    question_count: int | None
