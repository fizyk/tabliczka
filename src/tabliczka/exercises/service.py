"""The arithmetic operations, and finding them by id."""

from collections import Counter
from collections.abc import Sequence
from random import choice, randint

from tabliczka.exercises.models import Operation, Question


class Add:
    """Addition of two operands whose sum is at most the largest number."""

    id = "add"
    default_largest_number = 20
    smallest_largest_number = 2
    smallest_largest_factor: int | None = None

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return an addition question."""
        answer = randint(2, largest_number)
        x = randint(1, answer - 1)
        return Question(f"{x}+{answer - x}", answer, self.id)


class Subtract:
    """Subtraction asked as ``(x+y)-x``, with the minuend at most the largest number."""

    id = "subtract"
    default_largest_number = 20
    smallest_largest_number = 2
    smallest_largest_factor: int | None = None

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return a subtraction question."""
        minuend = randint(2, largest_number)
        x = randint(1, minuend - 1)
        return Question(f"{minuend}-{x}", minuend - x, self.id)


def factor_pairs(
    largest_number: int,
    *,
    largest_factor: int | None = None,
    smallest_first_factor: int = 1,
) -> list[tuple[int, int]]:
    """Return each ordered pair of factors whose product is at most ``largest_number``.

    Both factors are at most ``largest_factor`` when it is given. The first factor
    is at least ``smallest_first_factor``, the second at least 1.
    """
    if largest_factor is None or largest_factor > largest_number:
        largest_factor = largest_number
    return [
        (first, second)
        for first in range(smallest_first_factor, largest_factor + 1)
        for second in range(1, min(largest_number // first, largest_factor) + 1)
    ]


def largest_base(largest_number: int, exponent: int) -> int:
    """Return the largest base whose ``exponent`` power is within ``largest_number``."""
    base = 1
    while (base + 1) ** exponent <= largest_number:
        base += 1
    return base


class Multiply:
    """Multiplication of two factors whose product is at most the largest number.

    Both factors are at most the largest factor, when one is given.
    """

    id = "multiplication"
    default_largest_number = 100
    smallest_largest_number = 1
    smallest_largest_factor: int | None = 1

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return a multiplication question, each pair of factors equally likely."""
        x, y = choice(factor_pairs(largest_number, largest_factor=largest_factor))
        return Question(f"{x}x{y}", x * y, self.id)


class Divide:
    """Division ``(x*y):x``, with the dividend at most the largest number.

    The divisor and the quotient are at most the largest factor, when one is given.
    """

    id = "division"
    default_largest_number = 100
    smallest_largest_number = 1
    smallest_largest_factor: int | None = 1

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return a division question, each divisor and quotient equally likely."""
        divisor, quotient = choice(
            factor_pairs(largest_number, largest_factor=largest_factor)
        )
        dividend = divisor * quotient
        return Question(f"{dividend}:{divisor}", quotient, self.id)


class DivideWithRemainder:
    """Division with a remainder, with the dividend at most the largest number.

    The divisor and the quotient are at most the largest factor, when one is given.
    """

    id = "division_with_remainder"
    default_largest_number = 100
    smallest_largest_number = 3
    smallest_largest_factor: int | None = 2

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return a division question whose remainder is at least 1.

        Each divisor and quotient is equally likely.
        """
        divisor, quotient = choice(
            factor_pairs(
                largest_number - 1,
                largest_factor=largest_factor,
                smallest_first_factor=2,
            )
        )
        product = divisor * quotient
        remainder = randint(1, min(divisor - 1, largest_number - product))
        dividend = product + remainder
        return Question(f"{dividend}:{divisor}", quotient, self.id, remainder=remainder)


class Square:
    """The square of a base, with the square at most the largest number."""

    id = "square"
    default_largest_number = 100
    smallest_largest_number = 1
    smallest_largest_factor: int | None = None

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return a question about a square."""
        base = randint(1, largest_base(largest_number, exponent=2))
        return Question(f"{base}²", base**2, self.id)


class Cube:
    """The cube of a base, with the cube at most the largest number."""

    id = "cube"
    default_largest_number = 125
    smallest_largest_number = 1
    smallest_largest_factor: int | None = None

    def generate(
        self, largest_number: int, *, largest_factor: int | None = None
    ) -> Question:
        """Return a question about a cube."""
        base = randint(1, largest_base(largest_number, exponent=3))
        return Question(f"{base}³", base**3, self.id)


ADD = Add()
SUBTRACT = Subtract()
MULTIPLY = Multiply()
DIVIDE = Divide()
DIVIDE_WITH_REMAINDER = DivideWithRemainder()
SQUARE = Square()
CUBE = Cube()

OPERATIONS_BY_ID: dict[str, Operation] = {
    operation.id: operation
    for operation in (
        ADD,
        SUBTRACT,
        MULTIPLY,
        DIVIDE,
        DIVIDE_WITH_REMAINDER,
        SQUARE,
        CUBE,
    )
}


def get_operations(operation_ids: Sequence[str]) -> list[Operation]:
    """Return the operations with the given ids, in the same order.

    Reject ids no operation has, and ids given more than once.
    """
    unknown = set(operation_ids) - OPERATIONS_BY_ID.keys()
    if unknown:
        raise ValueError(
            f"Unknown operation ids {sorted(unknown)}. "
            f"Use ids from {list(OPERATIONS_BY_ID)}."
        )
    repeated = [
        operation_id
        for operation_id, uses in Counter(operation_ids).items()
        if uses > 1
    ]
    if repeated:
        raise ValueError(f"Operation ids {repeated} are repeated. Give each id once.")
    return [OPERATIONS_BY_ID[operation_id] for operation_id in operation_ids]
