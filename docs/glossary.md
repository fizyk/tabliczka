# Glossary

Polish terms are what the learner sees; identifiers are English.

## Drill

| Term | Definition | Canonical identifier | Where defined |
|---|---|---|---|
| drill (ćwiczenie) | A run of randomly chosen questions that lasts until the learner types the stop word, presses Ctrl+C or the stop button, or has answered the number of questions. | `Drill` | `src/tabliczka/practice/drill.py`, `Drill` |
| operation | An arithmetic skill a drill can ask questions about. | `Operation` | `src/tabliczka/exercises/models/operation.py`, `Operation` |
| operation id | The fixed name that identifies an operation in the scores. | `id`; values `add`, `subtract`, `multiplication`, `division`, `division_with_remainder`, `square`, `cube` | `src/tabliczka/exercises/models/operation.py`, `Operation.id` |
| addition (Dodawanie) | The operation that asks for the sum of two operands, the sum at most the largest number. | `ADD`, class `Add` | `src/tabliczka/exercises/service.py`, `Add` |
| subtraction (Odejmowanie) | The operation that asks `(x+y)-x`, so the answer is the operand `y`, with the minuend `x+y` at most the largest number. | `SUBTRACT`, class `Subtract` | `src/tabliczka/exercises/service.py`, `Subtract` |
| multiplication (Mnożenie) | The operation that asks for the product of two factors, the product at most the largest number. | `MULTIPLY`, class `Multiply` | `src/tabliczka/exercises/service.py`, `Multiply` |
| division (Dzielenie) | The operation that asks `(divisor×quotient):divisor`, answered with the quotient, with the dividend at most the largest number. | `DIVIDE`, class `Divide` | `src/tabliczka/exercises/service.py`, `Divide` |
| division with remainder (Dzielenie z resztą) | The operation that asks to divide a dividend that leaves a remainder of at least 1, answered with the quotient and the remainder, with the dividend at most the largest number. | `DIVIDE_WITH_REMAINDER`, class `DivideWithRemainder` | `src/tabliczka/exercises/service.py`, `DivideWithRemainder` |
| square (Kwadraty) | The operation that asks for the square of a base, the square at most the largest number, written `4²`. | `SQUARE`, class `Square` | `src/tabliczka/exercises/service.py`, `Square` |
| cube (Sześciany) | The operation that asks for the cube of a base, the cube at most the largest number, written `4³`. | `CUBE`, class `Cube` | `src/tabliczka/exercises/service.py`, `Cube` |
| operand | One of the two numbers an addition, subtraction or multiplication question is built from; in multiplication, a factor. | `x`, `y` | `src/tabliczka/exercises/service.py`, `Add.generate`, `Subtract.generate`, `Multiply.generate` |
| product (iloczyn) | The result of a multiplication, the number its largest number limits. | `product` | `src/tabliczka/exercises/service.py`, `Multiply` |
| factor pair | An ordered pair of factors whose product is within a limit, each factor within the largest factor when given; multiplication and both divisions pick one, each pair equally likely. | `factor_pairs` | `src/tabliczka/exercises/service.py`, `factor_pairs` |
| minuend (odjemna) | The number a subtraction question subtracts from, `x+y`. | `minuend` | `src/tabliczka/exercises/service.py`, `Subtract.generate` |
| dividend (dzielna) | The number a division question divides: `divisor × quotient`, plus the remainder in division with remainder. | `dividend` | `src/tabliczka/exercises/service.py`, `Divide.generate`, `DivideWithRemainder.generate` |
| divisor (dzielnik) | The number a division question divides by. | `divisor` | `src/tabliczka/exercises/service.py`, `Divide.generate`, `DivideWithRemainder.generate` |
| quotient (iloraz) | The result of a division, not counting what a division with remainder leaves over. | `quotient`; held as `Question.answer` | `src/tabliczka/exercises/service.py`, `Divide.generate`, `DivideWithRemainder.generate` |
| base (podstawa potęgi) | The number a square or cube question raises to a power. | `base` | `src/tabliczka/exercises/service.py`, `Square.generate`, `Cube.generate` |
| power (potęga) | The square or the cube of a base, the number its largest number limits. | `power` | `src/tabliczka/exercises/service.py`, `largest_base` |
| question | One exercise put to the learner, with its expected answer. | `Question` | `src/tabliczka/exercises/models/question.py`, `Question` |
| expression | The arithmetic a question asks about, such as `2+4`. | `expression` | `src/tabliczka/exercises/models/question.py`, `Question.expression` |
| prompt (Ile to) | The text of a question as shown to the learner: the operation's heading and the expression. | `question_text` | `src/tabliczka/ui/text.py`, `question_text` |
| answer (expected answer) | The correct result of a question; in division with remainder, the quotient. | `answer` | `src/tabliczka/exercises/models/question.py`, `Question.answer` |
| remainder (reszty, Ile reszty?) | What a division with remainder leaves over, asked for after the quotient; questions answered with one number have none. | `Question.remainder`; `REMAINDER_WORD` in the copy and the window, `REMAINDER_PROMPT` on the command line | `src/tabliczka/exercises/models/question.py`, `Question.remainder` |
| learner answer | What the learner types in reply to a question: a whole number or the stop word. | `LearnerAnswer` | `src/tabliczka/ui/cli.py`, `LearnerAnswer` |
| stop word (koniec) | The word that ends a drill when typed instead of an answer. | `STOP_WORD` | `src/tabliczka/ui/cli.py`, `STOP_WORD` |
| largest number (max, Największa liczba) | The highest value of the largest number in a question: the sum for addition, the minuend for subtraction, the product for multiplication, the dividend for division and division with remainder, the square or the cube for squares and cubes. | `largest_number`; `--max` on the command line; `LARGEST_NUMBER_LABEL` in the window | `src/tabliczka/exercises/models/operation.py`, `Operation.generate` |
| default largest number (jak zwykle) | The largest number an operation uses when the drill does not choose one: 20 for addition and subtraction, 125 for cubes, 100 for the others. | `default_largest_number`; shown as `DEFAULT_LARGEST_NUMBER_TEXT` in the window | `src/tabliczka/exercises/models/operation.py`, `Operation.default_largest_number` |
| smallest largest number | The lowest largest number an operation can ask questions with: 2 for addition and subtraction, 3 for division with remainder, 1 for the others. | `smallest_largest_number` | `src/tabliczka/exercises/models/operation.py`, `Operation.smallest_largest_number` |
| largest factor (max-czynnik, Największy czynnik, bez limitu) | The highest factor a drill allows: both factors in multiplication, the divisor and the quotient in division and division with remainder. Without it only the largest number limits them. | `largest_factor`; `--max-czynnik` on the command line; `LARGEST_FACTOR_LABEL`, `LARGEST_FACTOR_TOOLTIP` and `NO_LARGEST_FACTOR_TEXT` in the window | `src/tabliczka/exercises/models/operation.py`, `Operation.generate` |
| smallest largest factor | The lowest largest factor an operation can ask questions with: 1 for multiplication and division, 2 for division with remainder, and none for an operation without factors. | `smallest_largest_factor` | `src/tabliczka/exercises/models/operation.py`, `Operation.smallest_largest_factor` |
| number of questions (pytania, Liczba pytań) | How many questions a drill asks before the summary; without it the drill lasts until the learner stops. | `question_count`; `--pytania` on the command line; `QUESTION_COUNT_LABEL` in the window | `src/tabliczka/practice/drill.py`, `Drill.question_count` |

## Scoring

| Term | Definition | Canonical identifier | Where defined |
|---|---|---|---|
| scoreboard | The record of a drill's results, printed when the drill ends. | `Scoreboard` | `src/tabliczka/practice/models/scoreboard.py`, `Scoreboard` |
| score | The counts of correct and wrong answers, for one operation or for a whole drill. | `Score` | `src/tabliczka/practice/models/score.py`, `Score` |
| correct count (dobrze) | The number of questions answered correctly. | `correct` | `src/tabliczka/practice/models/score.py`, `Score.correct` |
| wrong count (źle) | The number of questions answered wrongly. | `wrong` | `src/tabliczka/practice/models/score.py`, `Score.wrong` |
| total | The correct and wrong counts summed over all operations in a drill. | `total` | `src/tabliczka/practice/models/summary.py`, `Summary.total` |
| summary (Twój wynik to) | The drill's total and each operation's score, shown when a drill ends. | `Summary`; shown by `print_summary` and `summary_html` | `src/tabliczka/practice/models/summary.py`, `Summary` |
| heading | The Polish name of an operation, opening its prompts and its section in the summary. | values of `OPERATION_HEADINGS_BY_ID` | `src/tabliczka/ui/text.py`, `OPERATION_HEADINGS_BY_ID` |

## Profile

| Term | Definition | Canonical identifier | Where defined |
|---|---|---|---|
| profile | The learner name and the drill: the operations, the largest number, the largest factor and the number of questions, as chosen on the start page and saved for each user account at each start. | `Profile`; returned by `StartPage.profile`, shown by `StartPage` | `src/tabliczka/profiles/models/profile.py`, `Profile` |
| empty profile | The profile of a user account with none saved: no learner name, no operations, each operation's default largest number, no largest factor and no limit on the number of questions. | `Profile` | `src/tabliczka/profiles/repository.py`, `ProfileRepository.read` |
| profile file | The JSON file in the user account's app data folder that keeps the profile. | `profile_path`; file name `PROFILE_FILE_NAME` | `src/tabliczka/profiles/service.py`, `profile_path` |

## Releases

| Term | Definition | Canonical identifier | Where defined |
|---|---|---|---|
| release | A published version of the program and its page on GitHub. | `Release` | `src/tabliczka/releases/models/release.py`, `Release` |
| version | A version number such as `0.5.0` or `0.5.0rc1`, written with a leading `v` in a release tag. | `Release.version`, a `packaging` `Version`; `__version__` | `src/tabliczka/releases/models/release.py`, `Release.version` |
| latest release | The most recent release published on GitHub, the one the program's version is compared with. | `LATEST_RELEASE_URL` | `src/tabliczka/releases/service.py`, `LATEST_RELEASE_URL` |
| newer release | A release whose version is later than the running program's. | `is_newer` | `src/tabliczka/releases/service.py`, `is_newer` |
| new version check | The request the packaged program sends to GitHub at start, in the background, for the latest release. | `NewVersionCheck` | `src/tabliczka/ui/gui/new_version_check.py`, `NewVersionCheck` |

## Command line

| Term | Definition | Canonical identifier | Where defined |
|---|---|---|---|
| learner name (imię ucznia) | The name the program greets the learner by. | `name`, `Profile.name`; `--imie` on the command line | `src/tabliczka/ui/cli.py`, `main` |
| addition drill (dodawanie) | The command that drills addition and subtraction. | `dodawanie` | `src/tabliczka/ui/cli.py`, `dodawanie` |
| multiplication drill (mnozenie) | The command that drills multiplication and division. | `mnozenie` | `src/tabliczka/ui/cli.py`, `mnozenie` |
| operation name (działanie) | The Polish name that chooses one operation with `--dzialanie`. | keys of `OPERATION_IDS_BY_NAME`; values `dodawanie`, `odejmowanie`, `mnozenie`, `dzielenie`, `dzielenie-z-reszta`, `kwadraty`, `szesciany` | `src/tabliczka/ui/cli.py`, `OPERATION_IDS_BY_NAME` |
| chosen drill (cwiczenie) | The command that drills the operations chosen with `--dzialanie`, all of them when none is chosen. | `cwiczenie`; `--dzialanie` | `src/tabliczka/ui/cli.py`, `cwiczenie` |

## Window

| Term | Definition | Canonical identifier | Where defined |
|---|---|---|---|
| start page (Zaczynamy) | The first page of the window, asking for the learner name and the drill: the operations, the largest number, the largest factor and the number of questions, showing the loaded profile. | `StartPage`; `start_button`, with its text in `START_BUTTON_TEXT` | `src/tabliczka/ui/gui/pages/start.py`, `StartPage` |
| question page | The page that asks a drill's questions one at a time. | `QuestionPage` | `src/tabliczka/ui/gui/pages/question.py`, `QuestionPage` |
| stop button (Koniec) | The button that ends a drill in the window and shows the summary, as the stop word does on the command line. | `stop_button`, with its text in `STOP_BUTTON_TEXT` | `src/tabliczka/ui/gui/pages/question.py`, `QuestionPage` |
| feedback (Dobrze, Niestety, źle) | What the learner is told after each answer: right, or wrong with the correct answer. | `CORRECT_FEEDBACK`, `wrong_feedback`, with the correct answer as said aloud in `answer_text`; coloured by `feedback_html` | `src/tabliczka/ui/text.py` |
| error message (Coś poszło nie tak) | The message the window shows for an unexpected error, with its traceback in the details. | `ERROR_MESSAGE`; shown by `show_error` | `src/tabliczka/ui/gui/text.py`, `ERROR_MESSAGE` |
| new version notice (Jest już nowa wersja programu) | The line above the pages naming a newer release and linking to its page. | `DrillWindow.new_version_notice`; text in `NEW_VERSION_TEXT`, `NEW_VERSION_LINK_TEXT` | `src/tabliczka/ui/gui/drill_window.py`, `DrillWindow.show_new_version` |

## Spelled two ways

- **Operation names.** Classes and singletons use verbs for the four arithmetic
  operations and division with remainder (`Add`, `Subtract`, `Multiply`, `Divide`,
  `DivideWithRemainder`) and nouns for the powers (`Square`, `Cube`), but operation
  ids mix verbs and nouns (`add`, `subtract`, `multiplication`, `division`,
  `division_with_remainder`, `square`, `cube`).
- **Learner name.** The command line option is `--imie`; the code holds it as `name`.
- **Multiplication drill.** The command is `mnozenie` (no Polish letters); the copy
  says `Mnożenie`.
- **App data folder.** The domain term and the test fixture say app data folder;
  `user_config_dir` is the library call that finds it.
- **Learner answer.** The type that reads it is `LearnerAnswer`; the values are
  `given_answer` and `given_remainder` in `run_drill`, `Drill.check_answer` and
  `QuestionPage`.
- **Newer release.** `releases/` and the docstrings say newer release (`is_newer`);
  the window's identifiers say new version (`NewVersionCheck`, `new_version_notice`,
  `NEW_VERSION_TEXT`), matching the copy, "nowa wersja programu".

## One word, two meanings

- **factor.** Strictly an operand of a multiplication; in `largest_factor` and
  `factor_pairs` it also covers a division's divisor and quotient.
- **`score`.** `Scoreboard.score` returns one operation's `Score`; the drill as a
  whole has `Summary.total`, also a `Score`.
- **ćwiczenie.** The copy uses it for any drill; the `cwiczenie` command is the
  chosen drill only.
- **`correct`.** The local `correct` in `check_answer` says whether one answer was
  right; `Score.correct` is the number of right answers.
