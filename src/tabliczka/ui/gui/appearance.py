"""The window's colours, font and stylesheet, as docs/design.md describes them."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication, QLabel, QPushButton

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

STYLESHEET = f"""
QLabel, QCheckBox, QLineEdit, QPushButton {{
    color: {INK_COLOUR};
    font-family: "{FONT_FAMILY}";
    font-size: 20px;
}}
QLineEdit {{
    min-height: 40px;
    padding: 0 8px;
    border: 2px solid {INK_COLOUR};
    background: {FIELD_COLOUR};
    selection-background-color: {INK_COLOUR};
    selection-color: {FIELD_COLOUR};
}}
QSpinBox, QLabel[limit="true"] {{
    font-family: "{FONT_FAMILY}";
    font-size: 16px;
}}
QSpinBox {{
    min-height: 32px;
}}
QPushButton {{
    min-height: 50px;
    padding: 0 24px;
    border: 3px solid {INK_COLOUR};
    background: {FIELD_COLOUR};
}}
QPushButton:pressed {{
    background: {GRID_COLOUR};
}}
QPushButton[main="true"] {{
    background: {INK_COLOUR};
    color: {FIELD_COLOUR};
    font-weight: bold;
}}
QPushButton[main="true"]:pressed {{
    background: {FADED_INK_COLOUR};
}}
QLineEdit:focus, QPushButton:focus {{
    border-color: {FOCUS_COLOUR};
}}
QPushButton[main="true"]:disabled {{
    border-color: {FADED_INK_COLOUR};
    background: {FADED_INK_COLOUR};
}}
"""


def use_light_colours(application: QApplication) -> None:
    """Keep the system's dark mode from changing the window's own colours."""
    application.styleHints().setColorScheme(Qt.ColorScheme.Light)


def load_font() -> None:
    """Make the bundled font available to the window."""
    for path in FONT_PATHS:
        # Loading the font from its bytes instead crashed Qt on first use.
        if QFontDatabase.addApplicationFont(str(path)) == -1:
            raise RuntimeError(
                f"Qt cannot read the bundled font {path.name}. "
                "Install the program again."
            )


def mark_limit(label: QLabel) -> None:
    """Show the label small, as one of a limit."""
    label.setProperty("limit", "true")


def mark_main(button: QPushButton) -> None:
    """Show the button as the main one of its page."""
    button.setProperty("main", "true")
