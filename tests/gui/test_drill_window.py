"""Tests for the window that moves between the pages."""

from unittest.mock import patch

import pytest
from packaging.version import Version
from PySide6.QtCore import QCoreApplication, QEvent, Qt
from PySide6.QtWidgets import QApplication
from pytestqt.qtbot import QtBot

from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.practice import Drill
from tabliczka.profiles import load_profile, save_profile
from tabliczka.profiles.models import Profile
from tabliczka.releases.models import Release
from tabliczka.ui.gui.drill_window import DrillWindow
from tabliczka.ui.gui.pages.question import QuestionPage
from tabliczka.ui.gui.pages.summary import SummaryPage


def test_drill_window(qtbot: QtBot, addition_only: None) -> None:
    """The learner answers each question, sees the feedback, then the summary."""
    # Given
    window = DrillWindow()
    qtbot.addWidget(window)
    window.start_page.name.setText("Ala")
    window.start_page.operation_boxes["add"].setChecked(True)
    window.start_page.question_count.setValue(2)
    qtbot.mouseClick(window.start_page.start_button, Qt.MouseButton.LeftButton)
    page = window.pages.currentWidget()
    assert isinstance(page, QuestionPage)

    # When / Then
    assert page.question_label.text() == "Dodawanie: Ile to 1+1?"
    qtbot.keyClicks(page.given_answer, "2")
    qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)
    assert "Dobrze!" in window.feedback.text()
    qtbot.keyClicks(page.given_answer, "4")
    qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)
    assert "Niestety, źle, prawidłowy wynik to 2." in window.feedback.text()
    summary = window.pages.currentWidget()
    assert isinstance(summary, SummaryPage)
    assert "1 - dobrze" in summary.summary_labels[0].text()
    assert "1 - źle" in summary.summary_labels[0].text()


def test_drill_window__stop(qtbot: QtBot, addition_only: None) -> None:
    """The stop button shows the summary of the answers so far."""
    # Given
    window = DrillWindow()
    qtbot.addWidget(window)
    window.start_page.name.setText("Ala")
    window.start_page.operation_boxes["add"].setChecked(True)
    qtbot.mouseClick(window.start_page.start_button, Qt.MouseButton.LeftButton)
    page = window.pages.currentWidget()
    assert isinstance(page, QuestionPage)
    qtbot.keyClicks(page.given_answer, "2")
    qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)

    # When
    qtbot.mouseClick(page.stop_button, Qt.MouseButton.LeftButton)

    # Then
    summary = window.pages.currentWidget()
    assert isinstance(summary, SummaryPage)
    assert "1 - dobrze" in summary.summary_labels[0].text()


def test_drill_window__saved_profile(qtbot: QtBot, addition_only: None) -> None:
    """The start page shows the saved profile, and starting saves and uses changes."""
    # Given
    operation_limits = {
        "add": OperationLimits(100),
        "multiplication": FactorOperationLimits(30, 10),
    }
    save_profile(Profile("Ala", operation_limits, question_count=5))
    window = DrillWindow()
    qtbot.addWidget(window)
    assert window.start_page.profile() == Profile(
        "Ala", operation_limits, question_count=5
    )
    window.start_page.largest_number_boxes["add"].setValue(50)

    # When
    with patch("tabliczka.ui.gui.drill_window.Drill", wraps=Drill) as drill:
        qtbot.mouseClick(window.start_page.start_button, Qt.MouseButton.LeftButton)

    # Then
    changed = {**operation_limits, "add": OperationLimits(50)}
    assert load_profile() == Profile("Ala", changed, question_count=5)
    drill.assert_called_once_with(changed, question_count=5)


def test_drill_window__new_version(qtbot: QtBot) -> None:
    """A newer release is named above the pages, linking to its page."""
    # Given
    window = DrillWindow()
    qtbot.addWidget(window)
    assert window.new_version_notice.isHidden()

    # When
    window.show_new_version(
        Release(
            Version("0.5.0"), "https://github.com/fizyk/tabliczka/releases/tag/v0.5.0"
        )
    )

    # Then
    assert not window.new_version_notice.isHidden()
    assert window.new_version_notice.text() == (
        "Jest już nowa wersja programu: 0.5.0. "
        '<a href="https://github.com/fizyk/tabliczka/releases/tag/v0.5.0">'
        "Zobacz ją tutaj</a>"
    )
    assert window.new_version_notice.openExternalLinks()
    assert window.new_version_notice.focusPolicy() == Qt.FocusPolicy.StrongFocus


def finish_drill(qtbot: QtBot, window: DrillWindow, answer: str) -> SummaryPage:
    """Start a drill from the start page, answer all its questions with ``answer``."""
    qtbot.mouseClick(window.start_page.start_button, Qt.MouseButton.LeftButton)
    page = window.pages.currentWidget()
    assert isinstance(page, QuestionPage)
    for _ in range(window.start_page.question_count.value()):
        qtbot.keyClicks(page.given_answer, answer)
        qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)
    summary = window.pages.currentWidget()
    assert isinstance(summary, SummaryPage)
    return summary


def shown_window(qtbot: QtBot) -> DrillWindow:
    """Return a shown, active window, ready to start a drill of two additions."""
    save_profile(Profile("Ala", {"add": OperationLimits(50)}, question_count=2))
    window = DrillWindow()
    qtbot.addWidget(window)
    window.show()
    window.activateWindow()
    qtbot.waitUntil(window.isActiveWindow)
    return window


def test_drill_window__start_over(qtbot: QtBot, addition_only: None) -> None:
    """Starting over shows the start page as it was, ready for the next drill."""
    # Given
    window = shown_window(qtbot)
    window.show_new_version(
        Release(
            Version("0.5.0"), "https://github.com/fizyk/tabliczka/releases/tag/v0.5.0"
        )
    )
    profile = window.start_page.profile()
    summary = finish_drill(qtbot, window, "2")
    assert QApplication.focusWidget() is summary.start_over_button

    # When
    with qtbot.waitSignal(summary.destroyed):
        qtbot.keyClick(summary.start_over_button, Qt.Key.Key_Space)
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)

    # Then
    assert window.pages.currentWidget() is window.start_page
    assert window.pages.count() == 1
    assert window.start_page.profile() == profile
    assert QApplication.focusWidget() is window.start_page.name
    assert window.feedback.text() == ""
    assert not window.new_version_notice.isHidden()


def test_drill_window__second_drill(qtbot: QtBot, addition_only: None) -> None:
    """The next drill's summary counts only its own answers."""
    # Given
    window = shown_window(qtbot)
    first = finish_drill(qtbot, window, "2")
    assert "2 - dobrze" in first.summary_labels[0].text()
    qtbot.mouseClick(first.start_over_button, Qt.MouseButton.LeftButton)

    # When
    second = finish_drill(qtbot, window, "3")

    # Then
    assert "0 - dobrze" in second.summary_labels[0].text()
    assert "2 - źle" in second.summary_labels[0].text()


@pytest.mark.parametrize("key", [Qt.Key.Key_Return, Qt.Key.Key_Enter])
def test_drill_window__enter_on_summary(
    qtbot: QtBot, addition_only: None, key: Qt.Key
) -> None:
    """Enter does not skip the summary."""
    # Given
    window = shown_window(qtbot)
    summary = finish_drill(qtbot, window, "2")
    assert QApplication.focusWidget() is summary.start_over_button

    # When
    qtbot.keyClick(summary.start_over_button, key)

    # Then
    assert window.pages.currentWidget() is summary
