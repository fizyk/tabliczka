"""Tests for the start page."""

import pytest
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QLabel, QSpinBox
from pytestqt.qtbot import QtBot

from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.profiles.models import Profile
from tabliczka.ui.gui.appearance import FADED_INK_COLOUR, STYLESHEET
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
    shown = {id_: box.text() for id_, box in page.largest_number_boxes.items()}
    assert shown == {
        "add": "20",
        "subtract": "20",
        "multiplication": "100",
        "division": "100",
        "division_with_remainder": "100",
        "square": "100",
        "cube": "125",
    }
    assert {box.text() for box in page.largest_factor_boxes.values()} == {"bez limitu"}
    labels = [label.text() for label in page.findChildren(QLabel)]
    assert labels.count("Największy czynnik:") == 1
    assert labels.count("Największy dzielnik i iloraz:") == 2


def test_start_page__limits_shown(qtbot: QtBot) -> None:
    """Only a chosen operation's limits and their labels are shown."""
    # Given
    qtbot.addWidget(page := StartPage(EMPTY_PROFILE))

    # When
    choose(page, "Ala", ["add", "division"])

    # Then
    for boxes in (page.largest_number_boxes, page.largest_factor_boxes):
        for operation_id, box in boxes.items():
            assert box.isHidden() is (operation_id not in ["add", "division"])
    shown_labels = [
        label.text()
        for label in page.findChildren(QLabel)
        if label.buddy() in page.findChildren(QSpinBox) and not label.isHidden()
    ]
    assert sorted(shown_labels) == [
        "Liczba pytań:",
        "Największa liczba:",
        "Największa liczba:",
        "Największy dzielnik i iloraz:",
    ]


@pytest.mark.parametrize(
    ("changes", "largest_number", "faded"),
    [
        ([], None, True),
        ([21, 20], 20, False),
    ],
)
def test_start_page__default_largest_number(
    qtbot: QtBot,
    changes: list[int],
    largest_number: int | None,
    *,
    faded: bool,
) -> None:
    """The default is lighter and not chosen until the box's value changes."""
    # Given
    page = StartPage(EMPTY_PROFILE)
    qtbot.addWidget(page)
    page.setStyleSheet(STYLESHEET)
    choose(page, "Ala", ["add"])
    box = page.largest_number_boxes["add"]

    # When
    for value in changes:
        box.setValue(value)

    # Then
    assert page.profile().operation_limits == {"add": OperationLimits(largest_number)}
    assert box.text() == "20"
    box.ensurePolished()
    colour = box.palette().color(QPalette.ColorRole.Text)
    assert (colour == QColor(FADED_INK_COLOUR)) is faded


def test_start_page__saved_default(qtbot: QtBot) -> None:
    """A saved number stays chosen even when it is the default."""
    # Given
    profile = Profile("Ala", {"add": OperationLimits(20)}, question_count=None)

    # When
    qtbot.addWidget(page := StartPage(profile))

    # Then
    assert page.profile() == profile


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
    """A box goes no lower than its operation allows; a factor's no limit is below."""
    # When
    qtbot.addWidget(page := StartPage(EMPTY_PROFILE))

    # Then
    assert page.largest_number_boxes[operation_id].minimum() == smallest_number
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
