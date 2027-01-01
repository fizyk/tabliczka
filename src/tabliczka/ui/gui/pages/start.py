"""The first page, asking for the learner's name and the drill."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from tabliczka.exercises import get_operations
from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.profiles.models import Profile
from tabliczka.ui.gui.appearance import mark_limit, mark_main
from tabliczka.ui.gui.notebook_paper import SquaresLayout
from tabliczka.ui.gui.text import (
    DEFAULT_LARGEST_NUMBER_TEXT,
    LARGEST_FACTOR_LABELS_BY_ID,
    LARGEST_NUMBER_LABEL,
    NAME_LABEL,
    NO_LARGEST_FACTOR_TEXT,
    NO_QUESTION_COUNT_TEXT,
    OPERATIONS_LABEL,
    QUESTION_COUNT_LABEL,
    START_BUTTON_TEXT,
)
from tabliczka.ui.text import OPERATION_HEADINGS_BY_ID

LARGEST_NUMBER_LIMIT = 1000
QUESTION_COUNT_LIMIT = 1000
FIRST_OPERATION_ROW = 2


class StartPage(QWidget):
    """Asks for the learner's name and the drill.

    The drill is the operations, each one's largest number and, for those with
    factors, largest factor, and the number of questions.
    """

    def __init__(self, profile: Profile) -> None:
        """Lay out the questions, showing the profile ready to change."""
        super().__init__()
        self.name = QLineEdit(profile.name)
        self.operation_boxes = {
            operation_id: QCheckBox(heading)
            for operation_id, heading in OPERATION_HEADINGS_BY_ID.items()
        }
        self.largest_number_boxes: dict[str, QSpinBox] = {}
        self.largest_factor_boxes: dict[str, QSpinBox] = {}
        self.question_count = QSpinBox()
        self.question_count.setMaximum(QUESTION_COUNT_LIMIT)
        self.question_count.setSpecialValueText(NO_QUESTION_COUNT_TEXT)
        self.question_count.setValue(profile.question_count or 0)
        self.start_button = QPushButton(START_BUTTON_TEXT)
        mark_main(self.start_button)

        count_row = FIRST_OPERATION_ROW + len(self.operation_boxes)
        button_row = count_row + 2
        layout = SquaresLayout(self, rows=button_row + 2, columns=21)
        name_label = QLabel(NAME_LABEL)
        name_label.setBuddy(self.name)
        layout.place(name_label, row=0, column=0, columns=5)
        layout.place(self.name, row=0, column=5, columns=12)
        layout.place(QLabel(OPERATIONS_LABEL), row=1, column=0, columns=5)
        for row, operation in enumerate(
            get_operations(list(self.operation_boxes)), start=FIRST_OPERATION_ROW
        ):
            box = self.operation_boxes[operation.id]
            box.setChecked(operation.id in profile.operation_limits)
            box.toggled.connect(self.update_enabled)
            layout.place(box, row=row, column=0, columns=5)
            limits = profile.operation_limits.get(operation.id)
            largest_number = limit_box(
                smallest=operation.smallest_largest_number,
                chosen=None if limits is None else limits.largest_number,
                no_limit_text=DEFAULT_LARGEST_NUMBER_TEXT,
            )
            self.largest_number_boxes[operation.id] = largest_number
            add_limit(
                layout,
                LARGEST_NUMBER_LABEL,
                largest_number,
                row=row,
                column=5,
                label_columns=4,
            )
            if operation.smallest_largest_factor is None:
                continue
            largest_factor = limit_box(
                smallest=operation.smallest_largest_factor,
                chosen=limits.largest_factor
                if isinstance(limits, FactorOperationLimits)
                else None,
                no_limit_text=NO_LARGEST_FACTOR_TEXT,
            )
            self.largest_factor_boxes[operation.id] = largest_factor
            label = LARGEST_FACTOR_LABELS_BY_ID[operation.id]
            add_limit(
                layout, label, largest_factor, row=row, column=12, label_columns=6
            )
        count_label = QLabel(QUESTION_COUNT_LABEL)
        count_label.setBuddy(self.question_count)
        layout.place(count_label, row=count_row, column=0, columns=5)
        layout.place(self.question_count, row=count_row, column=5, columns=3)
        layout.place(self.start_button, row=button_row, column=0, columns=6, rows=2)

        self.name.textChanged.connect(self.update_enabled)
        self.name.returnPressed.connect(self.start_button.click)
        self.update_enabled()

    def profile(self) -> Profile:
        """Return the typed name and the chosen operations and limits."""
        return Profile(
            name=self.learner_name(),
            operation_limits={
                operation_id: self.chosen_limits(operation_id)
                for operation_id in self.operation_ids()
            },
            question_count=self.chosen_question_count(),
        )

    def learner_name(self) -> str:
        """Return the typed name without surrounding spaces."""
        return self.name.text().strip()

    def operation_ids(self) -> list[str]:
        """Return the ids of the chosen operations."""
        return [
            operation_id
            for operation_id, box in self.operation_boxes.items()
            if box.isChecked()
        ]

    def chosen_limits(self, operation_id: str) -> OperationLimits:
        """Return the limits chosen for the operation with the given id."""
        largest_number = chosen_limit(self.largest_number_boxes[operation_id])
        largest_factor = self.largest_factor_boxes.get(operation_id)
        if largest_factor is None:
            return OperationLimits(largest_number)
        return FactorOperationLimits(largest_number, chosen_limit(largest_factor))

    def chosen_question_count(self) -> int | None:
        """Return the chosen number of questions, or ``None`` for no limit."""
        return self.question_count.value() or None

    def update_enabled(self) -> None:
        """Allow only the limits of chosen operations to be changed.

        Allow starting only with a name and at least one operation.
        """
        for limit_boxes in (self.largest_number_boxes, self.largest_factor_boxes):
            for operation_id, box in limit_boxes.items():
                box.setEnabled(self.operation_boxes[operation_id].isChecked())
        self.start_button.setEnabled(bool(self.learner_name() and self.operation_ids()))


def limit_box(*, smallest: int, chosen: int | None, no_limit_text: str) -> QSpinBox:
    """Return a box for a limit of at least ``smallest``, showing the chosen one.

    The box's minimum is one below, standing for no chosen limit.
    """
    box = QSpinBox()
    box.setRange(smallest - 1, LARGEST_NUMBER_LIMIT)
    box.setSpecialValueText(no_limit_text)
    box.setValue(box.minimum() if chosen is None else chosen)
    return box


def add_limit(
    layout: SquaresLayout,
    text: str,
    box: QSpinBox,
    *,
    row: int,
    column: int,
    label_columns: int,
) -> None:
    """Put the label in the row, starting at the column, and the box after it."""
    label = QLabel(text)
    label.setBuddy(box)
    label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    mark_limit(label)
    layout.place(label, row=row, column=column, columns=label_columns)
    layout.place(box, row=row, column=column + label_columns, columns=3)


def chosen_limit(box: QSpinBox) -> int | None:
    """Return the limit chosen in the box, or ``None`` when none is."""
    return None if box.value() == box.minimum() else box.value()
