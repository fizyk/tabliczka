"""Tests for the start page."""

import pytest
from PySide6.QtWidgets import QLabel
from pytestqt.qtbot import QtBot

from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.profiles.models import Profile
from tabliczka.ui.gui.pages.start import StartPage

EMPTY_PROFILE = Profile("", {}, question_count=None)
FACTOR_OPERATION_IDS = ["multiplication", "division", "division_with_remainder"]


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


def test_start_page__limit_boxes(qtbot: QtBot) -> None:
    """Each operation has a largest number, and those with factors a largest factor."""
    # When
    qtbot.addWidget(page := StartPage(EMPTY_PROFILE))

    # Then
    assert list(page.largest_number_boxes) == list(page.operation_boxes)
    assert list(page.largest_factor_boxes) == FACTOR_OPERATION_IDS
    assert {box.text() for box in page.largest_number_boxes.values()} == {"jak zwykle"}
    assert {box.text() for box in page.largest_factor_boxes.values()} == {"bez limitu"}
    labels = [label.text() for label in page.findChildren(QLabel)]
    assert labels.count("Największy czynnik:") == 1
    assert labels.count("Największy dzielnik i iloraz:") == 2


def test_start_page__limit_boxes_enabled(qtbot: QtBot) -> None:
    """Only a chosen operation's limits can be changed."""
    # Given
    qtbot.addWidget(page := StartPage(EMPTY_PROFILE))

    # When
    choose(page, "Ala", ["add", "division"])

    # Then
    for boxes in (page.largest_number_boxes, page.largest_factor_boxes):
        for operation_id, box in boxes.items():
            assert box.isEnabled() is (operation_id in ["add", "division"])


@pytest.mark.parametrize(
    ("operation_id", "smallest_number", "smallest_factor"),
    [
        ("add", 2, None),
        ("multiplication", 1, 1),
        ("division_with_remainder", 3, 2),
    ],
)
def test_start_page__smallest_limits(
    qtbot: QtBot,
    operation_id: str,
    smallest_number: int,
    smallest_factor: int | None,
) -> None:
    """A box goes no lower than its operation allows, below which is no limit."""
    # When
    qtbot.addWidget(page := StartPage(EMPTY_PROFILE))

    # Then
    assert page.largest_number_boxes[operation_id].minimum() == smallest_number - 1
    if smallest_factor is not None:
        assert page.largest_factor_boxes[operation_id].minimum() == smallest_factor - 1


def test_start_page__profile(qtbot: QtBot) -> None:
    """The typed name and each chosen operation's limits are returned together."""
    # Given
    qtbot.addWidget(page := StartPage(EMPTY_PROFILE))
    choose(page, " Ala ", ["multiplication", "add", "division"])
    page.largest_number_boxes["add"].setValue(100)
    page.largest_number_boxes["multiplication"].setValue(30)
    page.largest_factor_boxes["multiplication"].setValue(10)
    page.question_count.setValue(5)

    # When / Then
    assert page.profile() == Profile(
        "Ala",
        {
            "add": OperationLimits(100),
            "multiplication": FactorOperationLimits(30, 10),
            "division": FactorOperationLimits(),
        },
        question_count=5,
    )


@pytest.mark.parametrize(
    "profile",
    [
        Profile(
            "Ala",
            {"add": OperationLimits(12), "division": FactorOperationLimits(40, 4)},
            question_count=5,
        ),
        Profile(
            "Ala", {"multiplication": FactorOperationLimits()}, question_count=None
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
