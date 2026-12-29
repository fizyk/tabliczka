"""Asking a drill's questions, scoring the answers and summing the scores."""

from collections.abc import Iterator, Mapping, Sequence
from itertools import count
from random import choice

from tabliczka.exercises.models import (
    FactorOperationLimits,
    Operation,
    OperationLimits,
    Question,
)
from tabliczka.practice.models import Score, Scoreboard, Summary


def check_drill(
    operations: Sequence[Operation],
    *,
    operation_limits: Mapping[str, OperationLimits],
    question_count: int | None,
) -> None:
    """Reject a drill that could not ask its questions, or would ignore a limit."""
    if not operations:
        raise ValueError("A drill needs operation ids. Give at least one.")
    for operation in operations:
        check_limits(operation, operation_limits[operation.id])
    if question_count is not None and question_count < 1:
        raise ValueError(
            f"The question_count {question_count} is below 1. Give 1 or more, or None."
        )


def check_limits(operation: Operation, limits: OperationLimits) -> None:
    """Reject limits the operation does not have, or too small to ask with."""
    if (
        limits.largest_number is not None
        and limits.largest_number < operation.smallest_largest_number
    ):
        raise ValueError(
            f"The largest_number {limits.largest_number} is too small for operation "
            f"id {operation.id!r}. "
            f"Give {operation.smallest_largest_number} or more, or None."
        )
    if not isinstance(limits, FactorOperationLimits):
        return
    if operation.smallest_largest_factor is None:
        raise ValueError(
            f"The operation id {operation.id!r} has no factors. "
            "Give it OperationLimits, not FactorOperationLimits."
        )
    if (
        limits.largest_factor is not None
        and limits.largest_factor < operation.smallest_largest_factor
    ):
        raise ValueError(
            f"The largest_factor {limits.largest_factor} is too small for operation "
            f"id {operation.id!r}. "
            f"Give {operation.smallest_largest_factor} or more, or None."
        )


def ask_questions(
    operations: Sequence[Operation],
    *,
    operation_limits: Mapping[str, OperationLimits],
    question_count: int | None,
) -> Iterator[Question]:
    """Yield questions about random operations, ``question_count`` of them if set.

    Each operation uses its own limits, and its own default largest number when
    they give none.
    """
    for _ in count() if question_count is None else range(question_count):
        operation = choice(operations)
        limits = operation_limits[operation.id]
        yield operation.generate(
            operation.default_largest_number
            if limits.largest_number is None
            else limits.largest_number,
            largest_factor=limits.largest_factor
            if isinstance(limits, FactorOperationLimits)
            else None,
        )


def check_answer(
    scoreboard: Scoreboard,
    question: Question,
    given_answer: int,
    *,
    given_remainder: int | None,
) -> bool:
    """Record and return whether the given answer and remainder are right.

    Reject a remainder for a question with none, and no remainder for one with one.
    """
    if question.remainder is None and given_remainder is not None:
        raise ValueError(
            f"The question {question.expression} has no remainder. "
            "Give None as given_remainder."
        )
    if question.remainder is not None and given_remainder is None:
        raise ValueError(
            f"The question {question.expression} asks for a remainder. "
            "Give given_remainder as a whole number."
        )
    correct = (given_answer, given_remainder) == (question.answer, question.remainder)
    scoreboard.record(question.operation_id, correct=correct)
    return correct


def summarise(scoreboard: Scoreboard, operations: Sequence[Operation]) -> Summary:
    """Return each operation's score and their total."""
    scores = {operation.id: scoreboard.score(operation.id) for operation in operations}
    total = Score(
        correct=sum(score.correct for score in scores.values()),
        wrong=sum(score.wrong for score in scores.values()),
    )
    return Summary(total, scores)
