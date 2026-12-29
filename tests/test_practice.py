"""Tests for drills and their scores."""

import pytest

from tabliczka.exercises.models import (
    FactorOperationLimits,
    OperationLimits,
    Question,
)
from tabliczka.exercises.service import ADD, DIVIDE, MULTIPLY, SQUARE
from tabliczka.practice import Drill
from tabliczka.practice.models import Score, Scoreboard, Summary


def test_scoreboard() -> None:
    """The scoreboard counts each operation's answers."""
    # Given
    scoreboard = Scoreboard()

    # When
    scoreboard.record("add", correct=True)
    scoreboard.record("add", correct=False)
    scoreboard.record("subtract", correct=False)

    # Then
    assert scoreboard.score("add") == Score(correct=1, wrong=1)
    assert scoreboard.score("division") == Score()


def test_drill() -> None:
    """A drill starts with the operations whose limits it is given and no answers."""
    # Given
    operation_limits = {
        "division": FactorOperationLimits(12, 4),
        "add": OperationLimits(50),
    }

    # When
    drill = Drill(operation_limits, question_count=5)

    # Then
    assert drill.operations == [DIVIDE, ADD]
    assert drill.operation_limits == operation_limits
    assert drill.question_count == 5
    assert drill.scoreboard.scores == {}


@pytest.mark.parametrize(
    ("operation_limits", "question_count", "message"),
    [
        ({}, None, "A drill needs operation ids"),
        ({"power": OperationLimits()}, None, "Unknown operation ids"),
        (
            {"add": OperationLimits(1)},
            None,
            "largest_number 1 is too small for operation id 'add'. Give 2",
        ),
        (
            {"multiplication": FactorOperationLimits(), "subtract": OperationLimits(1)},
            None,
            "largest_number 1 is too small for operation id 'subtract'. Give 2",
        ),
        (
            {"multiplication": FactorOperationLimits(0)},
            None,
            "operation id 'multiplication'. Give 1",
        ),
        (
            {"division_with_remainder": FactorOperationLimits(2)},
            None,
            "operation id 'division_with_remainder'. Give 3",
        ),
        (
            {"multiplication": FactorOperationLimits(largest_factor=0)},
            None,
            "largest_factor 0 is too small for operation id 'multiplication'. Give 1",
        ),
        (
            {"division_with_remainder": FactorOperationLimits(largest_factor=1)},
            None,
            "operation id 'division_with_remainder'. Give 2",
        ),
        (
            {"add": FactorOperationLimits(), "multiplication": FactorOperationLimits()},
            None,
            "operation id 'add' has no factors",
        ),
        ({"add": OperationLimits()}, 0, "question_count 0 is below 1"),
    ],
)
def test_drill__rejects(
    operation_limits: dict[str, OperationLimits],
    question_count: int | None,
    message: str,
) -> None:
    """A drill with no operations, wrong limits or no questions fails."""
    with pytest.raises(ValueError, match=message):
        Drill(operation_limits, question_count=question_count)


@pytest.mark.parametrize(("question_count", "asked"), [(2, 2), (None, 50)])
def test_questions(
    monkeypatch: pytest.MonkeyPatch, question_count: int | None, asked: int
) -> None:
    """A drill asks ``question_count`` questions, or never stops without one."""
    # Given
    monkeypatch.setattr("tabliczka.practice.service.choice", lambda operations: ADD)
    questions = Drill(
        {"add": OperationLimits()}, question_count=question_count
    ).questions()

    # When
    taken = [question for question, _ in zip(questions, range(50), strict=False)]

    # Then
    assert len(taken) == asked


@pytest.mark.parametrize(
    ("largest_number", "upper_bounds"),
    [(None, [20, 10]), (49, [49, 10])],
)
def test_questions__largest_number(
    monkeypatch: pytest.MonkeyPatch, largest_number: int | None, upper_bounds: list[int]
) -> None:
    """Each operation uses its own largest number, or its default without one."""
    # Given
    operations = iter((ADD, SQUARE))
    monkeypatch.setattr(
        "tabliczka.practice.service.choice", lambda choices: next(operations)
    )
    asked_upper_bounds: list[int] = []

    def randint(low: int, high: int) -> int:
        asked_upper_bounds.append(high)
        return low

    monkeypatch.setattr("tabliczka.exercises.service.randint", randint)
    drill = Drill(
        {"add": OperationLimits(largest_number), "square": OperationLimits()},
        question_count=2,
    )

    # When
    list(drill.questions())

    # Then
    assert [asked_upper_bounds[0], asked_upper_bounds[2]] == upper_bounds


def test_questions__limits_per_operation(monkeypatch: pytest.MonkeyPatch) -> None:
    """Addition up to 100 and multiplication up to 30 go in one drill."""
    # Given
    operations = iter((ADD, MULTIPLY) * 100)
    monkeypatch.setattr(
        "tabliczka.practice.service.choice", lambda choices: next(operations)
    )
    drill = Drill(
        {
            "add": OperationLimits(100),
            "multiplication": FactorOperationLimits(30, 10),
        },
        question_count=200,
    )

    # When
    questions = list(drill.questions())

    # Then
    sums = [question.answer for question in questions[::2]]
    assert 30 < max(sums) <= 100
    for question in questions[1::2]:
        first, second = (int(factor) for factor in question.expression.split("x"))
        assert first <= 10 and second <= 10
        assert question.answer <= 30


@pytest.mark.parametrize(
    ("offset", "correct", "score"),
    [(0, True, Score(correct=1)), (1, False, Score(wrong=1))],
)
def test_check_answer(offset: int, *, correct: bool, score: Score) -> None:
    """An answer is checked against the question and counted for its operation."""
    # Given
    drill = Drill({"add": OperationLimits()})
    question = ADD.generate(10)
    given_answer = question.answer + offset

    # When
    result = drill.check_answer(question, given_answer)

    # Then
    assert result is correct
    assert drill.scoreboard.score("add") == score


@pytest.mark.parametrize(
    ("given_answer", "given_remainder", "correct"),
    [(3, 2, True), (2, 2, False), (3, 1, False)],
)
def test_check_answer__remainder(
    given_answer: int, given_remainder: int, *, correct: bool
) -> None:
    """A division with remainder is right only with both the quotient and remainder."""
    # Given
    drill = Drill({"division_with_remainder": FactorOperationLimits()})
    question = Question("17:5", 3, "division_with_remainder", remainder=2)

    # When
    result = drill.check_answer(question, given_answer, given_remainder=given_remainder)

    # Then
    assert result is correct


@pytest.mark.parametrize(
    ("question", "given_remainder", "message"),
    [
        (
            Question("1+1", 2, "add"),
            0,
            r"The question 1\+1 has no remainder\. Give None as given_remainder\.",
        ),
        (
            Question("17:5", 3, "division_with_remainder", remainder=2),
            None,
            r"The question 17:5 asks for a remainder\. "
            r"Give given_remainder as a whole number\.",
        ),
    ],
)
def test_check_answer__rejects(
    question: Question, given_remainder: int | None, message: str
) -> None:
    """A remainder for a question with none, or none for one with one, is rejected."""
    # Given
    drill = Drill(
        {"add": OperationLimits(), "division_with_remainder": FactorOperationLimits()}
    )

    # When / Then
    with pytest.raises(ValueError, match=message):
        drill.check_answer(question, question.answer, given_remainder=given_remainder)
    assert drill.summary().total == Score()


def test_summary() -> None:
    """The summary sums the drill's scores and lists each operation's, in order."""
    # Given
    drill = Drill(
        {
            "subtract": OperationLimits(),
            "add": OperationLimits(),
            "division": FactorOperationLimits(),
        }
    )
    drill.scoreboard.record("add", correct=True)
    drill.scoreboard.record("add", correct=False)
    drill.scoreboard.record("subtract", correct=False)
    drill.scoreboard.record("multiplication", correct=True)

    # When
    summary = drill.summary()

    # Then
    assert summary == Summary(
        total=Score(correct=1, wrong=2),
        scores={
            "subtract": Score(wrong=1),
            "add": Score(correct=1, wrong=1),
            "division": Score(),
        },
    )
    assert list(summary.scores) == ["subtract", "add", "division"]


def test_summary__keeps_scores_when_answers_follow() -> None:
    """A summary keeps the scores it was made with after more answers."""
    # Given
    drill = Drill({"add": OperationLimits()})
    drill.check_answer(ADD.generate(10), 0)
    summary = drill.summary()

    # When
    drill.check_answer(ADD.generate(10), 0)

    # Then
    assert summary.scores == {"add": Score(wrong=1)}
    assert summary.total == Score(wrong=1)
