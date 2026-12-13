"""Tests for the start page."""

import pytest
from pytestqt.qtbot import QtBot

from tabliczka.profiles.models import Profile
from tabliczka.ui.gui.pages.start import StartPage

EMPTY_PROFILE = Profile(
    "", (), largest_number=None, largest_factor=None, question_count=None
)


def choose(page: StartPage, name: str, operation_ids: list[str]) -> None:
    """Type the name and choose only the operations with the given ids."""
    page.name.setText(name)
    for operation_id, box in page.operation_boxes.items():
        box.setChecked(operation_id in operation_ids)


@pytest.mark.parametrize(
    ("name", "operation_ids", "enabled"),
    [
        ("Ala", ["add"], True),
        ("  ", ["add"], False),
        ("Ala", [], False),
    ],
)
def test_start_page__start_button(
    qtbot: QtBot,
    name: str,
    operation_ids: list[str],
    *,
    enabled: bool,
) -> None:
    """The drill starts only with a name and at least one operation."""
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)

    # When
    choose(page, name, operation_ids)

    # Then
    assert page.start_button.isEnabled() is enabled


@pytest.mark.parametrize(
    ("operation_ids", "minimum"),
    [(["add", "subtract"], 1), (["multiplication", "division"], 0), ([], 0)],
)
def test_start_page__largest_number_default(
    qtbot: QtBot, operation_ids: list[str], minimum: int
) -> None:
    """The largest number stays each operation's own until chosen."""
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)

    # When
    choose(page, "Ala", operation_ids)

    # Then
    assert page.largest_number.minimum() == minimum
    assert page.largest_number.text() == "jak zwykle"
    assert page.chosen_largest_number() is None


@pytest.mark.parametrize(("chosen", "largest_number"), [(1, 2), (5, 5)])
def test_start_page__largest_number_chosen(
    qtbot: QtBot, chosen: int, largest_number: int
) -> None:
    """A chosen largest number stays chosen, raised to what the operations allow."""
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)
    choose(page, "Ala", ["multiplication"])
    page.largest_number.setValue(chosen)

    # When
    page.operation_boxes["add"].setChecked(True)

    # Then
    assert page.chosen_largest_number() == largest_number


@pytest.mark.parametrize(
    ("operation_ids", "minimum", "enabled"),
    [
        (["multiplication", "add"], 0, True),
        (["division_with_remainder"], 1, True),
        (["add", "square"], 0, False),
    ],
)
def test_start_page__largest_factor_default(
    qtbot: QtBot, operation_ids: list[str], minimum: int, *, enabled: bool
) -> None:
    """The largest factor stays unlimited until chosen.

    It can be chosen only when an operation has factors.
    """
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)

    # When
    choose(page, "Ala", operation_ids)

    # Then
    assert page.largest_factor.minimum() == minimum
    assert page.largest_factor.text() == "bez limitu"
    assert page.largest_factor.isEnabled() is enabled
    assert page.chosen_largest_factor() is None


@pytest.mark.parametrize(
    ("operation_id", "largest_factor"),
    [("division_with_remainder", 2), ("add", None)],
)
def test_start_page__largest_factor_chosen(
    qtbot: QtBot, operation_id: str, largest_factor: int | None
) -> None:
    """A chosen largest factor is raised to what the operations allow.

    It is dropped while no chosen operation has factors.
    """
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)
    choose(page, "Ala", ["multiplication"])
    page.largest_factor.setValue(1)

    # When
    choose(page, "Ala", [operation_id])

    # Then
    assert page.chosen_largest_factor() == largest_factor


@pytest.mark.parametrize(
    ("largest_number", "largest_factor", "question_count", "profile"),
    [
        (
            12,
            4,
            5,
            Profile(
                "Ala",
                ("add", "division"),
                largest_number=12,
                largest_factor=4,
                question_count=5,
            ),
        ),
        (
            0,
            0,
            0,
            Profile(
                "Ala",
                ("add", "division"),
                largest_number=None,
                largest_factor=None,
                question_count=None,
            ),
        ),
    ],
)
def test_start_page__profile(
    qtbot: QtBot,
    largest_number: int,
    largest_factor: int,
    question_count: int,
    profile: Profile,
) -> None:
    """The typed name and the chosen operations and limits are returned together."""
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)
    choose(page, " Ala ", ["division", "add"])
    page.largest_number.setValue(largest_number)
    page.largest_factor.setValue(largest_factor)
    page.question_count.setValue(question_count)

    # When / Then
    assert page.profile() == profile


@pytest.mark.parametrize(
    "profile",
    [
        Profile(
            "Ala",
            ("add", "division"),
            largest_number=12,
            largest_factor=4,
            question_count=5,
        ),
        Profile(
            "Ala",
            ("multiplication",),
            largest_number=None,
            largest_factor=None,
            question_count=None,
        ),
    ],
)
def test_start_page__shows_profile(qtbot: QtBot, profile: Profile) -> None:
    """A page built from a profile returns it unchanged."""
    # When
    qtbot.addWidget(page := StartPage(profile))

    # Then
    assert page.profile() == profile
    assert page.start_button.isEnabled()
