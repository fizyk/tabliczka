# Design of the window

The window looks like a page of a squared maths notebook. It helps a child of 8 to 10
focus on one question, so it is calm: no mascots, points, sounds, timers or animation.

The colours are in `src/tabliczka/ui/gui/appearance.py`, the sizes of text and borders
in `stylesheet.qss` and the squares in `notebook_paper.py`. This page says what each is
for.

## Paper

- Squares of 40 px, drawn from the top left corner of the window. Large digits are two
  squares high. Each digit takes one square of width, so a number reads as one, and a
  sign such as `×` or `=` takes two.
- A red margin line after the third square. Page content starts one square after it,
  at 160 px, and stays one square away from the other edges.
- Everything on a page starts and ends on a line of the paper, and a row of text is one
  square high. `SquaresLayout` places widgets by counting squares; use it for every
  page.

## Colours

| Name | Used for |
|---|---|
| `PAPER_COLOUR` | The page. |
| `GRID_COLOUR` | The squares. |
| `MARGIN_LINE_COLOUR` | The margin line only, never text. |
| `INK_COLOUR` | Text, borders and the main button, and right answers. |
| `FADED_INK_COLOUR` | What is no longer current, such as a crossed-out answer, a default limit not yet changed, and a disabled main button. |
| `MISTAKE_COLOUR` | The correction of a wrong answer. |
| `FOCUS_COLOUR` | The border of the field or button with the keyboard focus. |
| `FIELD_COLOUR` | Fields and buttons, and text on the main button. |

Colour never carries a meaning alone: a word, a mark or a crossing out says it too.
Nobody has to tell red from green. The colours stay the same in the system's dark mode.

## Text

The font is Andika, regular and bold, made for people learning to read.

| Text | Size |
|---|---|
| Digits of the current question and of the answer typed | 68 px |
| The result heading of the summary, from #80 on | 56 px, bold |
| Labels, buttons and ordinary text | 20 px or more |
| Limits, set by the parent | 16 px |

## Fields and buttons

- Square corners. Fields are one square high and buttons two. The fields for an answer
  are two squares high, as high as the question's digits.
- Each page has at most one main button, filled with ink, for what comes next. The
  others are outlined.
- Limits keep the system's number box, with its arrows.
