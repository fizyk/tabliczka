"""Tests for the window's colours, font and paper."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFontDatabase
from PySide6.QtWidgets import QApplication
from pytestqt.qtbot import QtBot

from tabliczka.ui.gui.appearance import (
    FONT_FAMILY,
    GRID_COLOUR,
    INK_COLOUR,
    MARGIN_LINE_COLOUR,
    PAPER_COLOUR,
    load_font,
    use_light_colours,
)
from tabliczka.ui.gui.drill_window import DrillWindow
from tabliczka.ui.gui.notebook_paper import (
    MARGIN_LINE_LEFT,
    SQUARE_SIZE,
    NotebookPaper,
)


def test_load_font(qapp: QApplication) -> None:
    """The bundled font is ready in regular and bold, with the Polish letters."""
    # When
    load_font()

    # Then
    assert {"Regular", "Bold"} <= set(QFontDatabase.styles(FONT_FAMILY))
    assert QFontDatabase.WritingSystem.Latin in QFontDatabase.writingSystems(
        FONT_FAMILY
    )


def test_load_font__unreadable(
    monkeypatch: pytest.MonkeyPatch, qapp: QApplication, tmp_path: Path
) -> None:
    """A font file Qt cannot read stops the program."""
    # Given
    path = tmp_path / "broken.ttf"
    path.write_bytes(b"not a font")
    monkeypatch.setattr("tabliczka.ui.gui.appearance.FONT_PATHS", (path,))

    # When / Then
    with pytest.raises(RuntimeError, match="broken.ttf"):
        load_font()


def test_use_light_colours() -> None:
    """The system's dark mode does not reach the window."""
    # Given
    application_mock = MagicMock(spec=QApplication)

    # When
    use_light_colours(application_mock)

    # Then
    application_mock.styleHints().setColorScheme.assert_called_once_with(
        Qt.ColorScheme.Light
    )


def test_notebook_paper(qtbot: QtBot) -> None:
    """The paper is squared, with a margin line on the left."""
    # Given
    paper = NotebookPaper()
    qtbot.addWidget(paper)
    paper.resize(400, 200)

    # When
    image = paper.grab().toImage()

    # Then
    half_square = SQUARE_SIZE // 2
    assert image.pixelColor(half_square, half_square) == QColor(PAPER_COLOUR)
    assert image.pixelColor(SQUARE_SIZE, half_square) == QColor(GRID_COLOUR)
    assert image.pixelColor(half_square, SQUARE_SIZE) == QColor(GRID_COLOUR)
    assert image.pixelColor(MARGIN_LINE_LEFT, half_square) == QColor(MARGIN_LINE_COLOUR)


def test_main_button(qtbot: QtBot) -> None:
    """The main button of the start page is filled with ink."""
    # Given
    window = DrillWindow()
    qtbot.addWidget(window)
    window.start_page.name.setText("Ala")
    window.start_page.operation_boxes["add"].setChecked(True)

    # When
    image = window.start_page.start_button.grab().toImage()

    # Then
    assert image.pixelColor(10, image.height() // 2) == QColor(INK_COLOUR)
