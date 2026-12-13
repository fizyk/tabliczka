"""Tests for the arithmetic operations."""

import re

import pytest

from tabliczka.exercises import get_operations
from tabliczka.exercises.models import Operation
from tabliczka.exercises.service import (
    ADD,
    CUBE,
    DIVIDE,
    DIVIDE_WITH_REMAINDER,
    MULTIPLY,
    SQUARE,
    SUBTRACT,
    factor_pairs,
    largest_base,
)


@pytest.mark.parametrize(
    (
        "operation",
        "numbers",
        "expected_expression",
        "expected_answer",
        "expected_remainder",
        "expected_id",
    ),
    [
        (ADD, (6, 2), "2+4", 6, None, "add"),
        (SUBTRACT, (6, 2), "6-2", 4, None, "subtract"),
        (MULTIPLY, (), "6x2", 12, None, "multiplication"),
        (DIVIDE, (), "12:6", 2, None, "division"),
        (DIVIDE_WITH_REMAINDER, (3,), "15:6", 2, 3, "division_with_remainder"),
        (SQUARE, (6,), "6²", 36, None, "square"),
        (CUBE, (6,), "6³", 216, None, "cube"),
    ],
)
def test_generate(
    monkeypatch: pytest.MonkeyPatch,
    operation: Operation,
    numbers: tuple[int, ...],
    expected_expression: str,
    expected_answer: int,
    expected_remainder: int | None,
    expected_id: str,
) -> None:
    """Generated questions keep their expression, answer, remainder and operation id."""
    # Given
    chosen_numbers = iter(numbers)
    monkeypatch.setattr(
        "tabliczka.exercises.service.randint", lambda low, high: next(chosen_numbers)
    )
    monkeypatch.setattr("tabliczka.exercises.service.choice", lambda pairs: (6, 2))

    # When
    question = operation.generate(1000)

    # Then
    assert question.expression == expected_expression
    assert question.answer == expected_answer
    assert question.remainder == expected_remainder
    assert question.operation_id == expected_id


@pytest.mark.parametrize(
    ("operation", "default_largest_number"),
    [
        (ADD, 20),
        (SUBTRACT, 20),
        (MULTIPLY, 100),
        (DIVIDE, 100),
        (DIVIDE_WITH_REMAINDER, 100),
        (SQUARE, 100),
        (CUBE, 125),
    ],
)
def test_default_largest_number(
    operation: Operation, default_largest_number: int
) -> None:
    """Addition and subtraction default to 20, cubes to 125, the others to 100."""
    assert operation.default_largest_number == default_largest_number


@pytest.mark.parametrize(
    ("operation", "smallest_largest_number"),
    [
        (ADD, 2),
        (SUBTRACT, 2),
        (MULTIPLY, 1),
        (DIVIDE, 1),
        (DIVIDE_WITH_REMAINDER, 3),
        (SQUARE, 1),
        (CUBE, 1),
    ],
)
def test_generate__smallest_largest_number(
    operation: Operation, smallest_largest_number: int
) -> None:
    """Each operation can generate a question with its smallest largest number."""
    # When
    question = operation.generate(smallest_largest_number)

    # Then
    assert operation.smallest_largest_number == smallest_largest_number
    assert question.answer >= 1


@pytest.mark.parametrize(
    ("operation", "smallest_largest_factor"),
    [
        (ADD, None),
        (SUBTRACT, None),
        (MULTIPLY, 1),
        (DIVIDE, 1),
        (DIVIDE_WITH_REMAINDER, 2),
        (SQUARE, None),
        (CUBE, None),
    ],
)
def test_smallest_largest_factor(
    operation: Operation, smallest_largest_factor: int | None
) -> None:
    """Multiplication and division take a largest factor of 1, with remainder of 2.

    Operations without factors have none.
    """
    assert operation.smallest_largest_factor == smallest_largest_factor


def numbers_in(expression: str) -> list[int]:
    """Return the numbers a question's expression asks about."""
    return [int(number) for number in re.findall(r"\d+", expression)]


@pytest.mark.parametrize("operation", [ADD, SUBTRACT])
@pytest.mark.parametrize("largest_number", [2, 7])
def test_generate__sum_within_largest_number(
    operation: Operation, largest_number: int
) -> None:
    """Addition and subtraction keep the operands' sum within ``largest_number``."""
    for _ in range(100):
        # When
        question = operation.generate(largest_number)

        # Then
        first, second = numbers_in(question.expression)
        if operation is ADD:
            assert first >= 1 and second >= 1
            assert question.answer == first + second <= largest_number
        else:
            assert second >= 1 and question.answer >= 1
            assert first == second + question.answer <= largest_number


@pytest.mark.parametrize("operation", [MULTIPLY, DIVIDE])
@pytest.mark.parametrize("largest_number", [1, 30])
def test_generate__product_within_largest_number(
    operation: Operation, largest_number: int
) -> None:
    """Multiplication keeps the product, and division the dividend, within the limit."""
    for _ in range(100):
        # When
        question = operation.generate(largest_number)

        # Then
        first, second = numbers_in(question.expression)
        if operation is MULTIPLY:
            factors = [first, second]
            product = question.answer
        else:
            factors = [second, question.answer]
            product = first
        assert all(factor >= 1 for factor in factors)
        assert product == factors[0] * factors[1] <= largest_number


@pytest.mark.parametrize("operation", [MULTIPLY, DIVIDE])
@pytest.mark.parametrize(("largest_number", "largest_factor"), [(30, 10), (100, 1)])
def test_generate__factors_within_largest_factor(
    operation: Operation, largest_number: int, largest_factor: int
) -> None:
    """Multiplication keeps both factors, and division the divisor and quotient, within.

    The product, or the dividend, stays within ``largest_number``.
    """
    for _ in range(100):
        # When
        question = operation.generate(largest_number, largest_factor=largest_factor)

        # Then
        first, second = numbers_in(question.expression)
        if operation is MULTIPLY:
            factors = [first, second]
            product = question.answer
        else:
            factors = [second, question.answer]
            product = first
        assert all(1 <= factor <= largest_factor for factor in factors)
        assert product <= largest_number


@pytest.mark.parametrize(("largest_number", "largest_factor"), [(30, 4), (3, 2)])
def test_generate__divisor_and_quotient_within_largest_factor(
    largest_number: int, largest_factor: int
) -> None:
    """Division with remainder keeps the divisor and quotient within the largest factor.

    The dividend stays within ``largest_number``.
    """
    for _ in range(100):
        # When
        question = DIVIDE_WITH_REMAINDER.generate(
            largest_number, largest_factor=largest_factor
        )

        # Then
        dividend, divisor = numbers_in(question.expression)
        assert 2 <= divisor <= largest_factor
        assert 1 <= question.answer <= largest_factor
        assert dividend <= largest_number


@pytest.mark.parametrize("largest_number", [3, 30])
def test_generate__dividend_within_largest_number(largest_number: int) -> None:
    """Division with remainder keeps the dividend within ``largest_number``.

    The remainder stays between 1 and one below the divisor.
    """
    for _ in range(100):
        # When
        question = DIVIDE_WITH_REMAINDER.generate(largest_number)

        # Then
        dividend, divisor = numbers_in(question.expression)
        assert question.remainder is not None
        assert dividend == divisor * question.answer + question.remainder
        assert dividend <= largest_number
        assert divisor >= 2
        assert question.answer >= 1
        assert 1 <= question.remainder < divisor


@pytest.mark.parametrize(("operation", "power"), [(SQUARE, 2), (CUBE, 3)])
@pytest.mark.parametrize("largest_number", [1, 30])
def test_generate__power_within_largest_number(
    operation: Operation, power: int, largest_number: int
) -> None:
    """Squares and cubes keep the square or the cube within ``largest_number``."""
    for _ in range(100):
        # When
        question = operation.generate(largest_number)

        # Then
        [base] = numbers_in(question.expression)
        assert base >= 1
        assert question.answer == base**power <= largest_number


def test_factor_pairs() -> None:
    """Every ordered pair of factors within the product is listed once."""
    assert factor_pairs(4) == [
        (1, 1),
        (1, 2),
        (1, 3),
        (1, 4),
        (2, 1),
        (2, 2),
        (3, 1),
        (4, 1),
    ]


def test_factor_pairs__smallest_first_factor() -> None:
    """No pair starts below the smallest first factor."""
    assert factor_pairs(4, smallest_first_factor=2) == [(2, 1), (2, 2), (3, 1), (4, 1)]


@pytest.mark.parametrize(
    ("smallest_first_factor", "pairs"),
    [(1, [(1, 1), (1, 2), (2, 1), (2, 2)]), (2, [(2, 1), (2, 2)])],
)
def test_factor_pairs__largest_factor(
    smallest_first_factor: int, pairs: list[tuple[int, int]]
) -> None:
    """No factor goes above the largest factor, even with room in the product."""
    assert (
        factor_pairs(6, largest_factor=2, smallest_first_factor=smallest_first_factor)
        == pairs
    )


@pytest.mark.parametrize(
    ("largest_number", "exponent", "base"),
    [(1, 2, 1), (99, 2, 9), (100, 2, 10), (124, 3, 4), (125, 3, 5)],
)
def test_largest_base(largest_number: int, exponent: int, base: int) -> None:
    """The base is the largest whose power stays within ``largest_number``."""
    assert largest_base(largest_number, exponent=exponent) == base


def test_get_operations() -> None:
    """Operations come back in the order their ids were given."""
    assert get_operations(["division", "add"]) == [DIVIDE, ADD]


@pytest.mark.parametrize(
    ("operation_ids", "message"),
    [
        (["add", "power"], r"Unknown operation ids \['power'\]"),
        (["add", "division", "add"], r"Operation ids \['add'\] are repeated"),
    ],
)
def test_get_operations__rejects(operation_ids: list[str], message: str) -> None:
    """An id no operation has, or one given twice, is rejected."""
    with pytest.raises(ValueError, match=message):
        get_operations(operation_ids)
