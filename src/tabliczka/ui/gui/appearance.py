"""The window's colours, font and stylesheet, as docs/design.md describes them."""

from pathlib import Path
from string import Template

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QPushButton,
    QSpinBox,
    QWidget,
)

PAPER_COLOUR = "#FCFEFF"
GRID_COLOUR = "#D5E4F0"
MARGIN_LINE_COLOUR = "#D9607A"
INK_COLOUR = "#1B2A5B"
FADED_INK_COLOUR = "#6B7596"
MISTAKE_COLOUR = "#A84300"
FOCUS_COLOUR = "#3D7BD9"
FIELD_COLOUR = "#FFFFFF"

FONT_FAMILY = "Andika"
FONT_PATHS = (
    Path(__file__).parent / "fonts" / "Andika-Regular.ttf",
    Path(__file__).parent / "fonts" / "Andika-Bold.ttf",
)

STYLESHEET = Template(
    (Path(__file__).parent / "stylesheet.qss").read_text(encoding="utf-8")
).substitute(
    font_family=FONT_FAMILY,
    grid_colour=GRID_COLOUR,
    ink_colour=INK_COLOUR,
    faded_ink_colour=FADED_INK_COLOUR,
    focus_colour=FOCUS_COLOUR,
    field_colour=FIELD_COLOUR,
)


def use_light_colours(application: QApplication) -> None:
    """Keep the system's dark mode from changing the window's own colours."""
    application.styleHints().setColorScheme(Qt.ColorScheme.Light)


def load_font() -> None:
    """Make the bundled font available to the window."""
    for path in FONT_PATHS:
        if QFontDatabase.addApplicationFont(str(path)) == -1:
            raise RuntimeError(
                f"Qt cannot read the bundled font {path.name}. "
                "Install the program again."
            )


def mark_digits(widget: QWidget) -> None:
    """Show the widget's text as large as the digits of a question."""
    widget.setProperty("digits", "true")


def mark_limit(label: QLabel) -> None:
    """Show the label small, as one of a limit."""
    label.setProperty("limit", "true")


def mark_untouched(box: QSpinBox, *, untouched: bool) -> None:
    """Show the box's number lighter while it is untouched."""
    box.setProperty("untouched", untouched)
    # Qt applies a changed property's style only when asked to.
    box.style().unpolish(box)
    box.style().polish(box)


def mark_main(button: QPushButton) -> None:
    """Show the button as the main one of its page."""
    button.setProperty("main", "true")
