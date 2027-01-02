# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Python 3.15 is pinned in `mise.toml`; dependencies are managed with `uv`.

```sh
uv run pytest                                # all tests
uv run pytest tests/test_practice.py::<name> # one test
uv run tabliczka                             # the window
uv run python -m tabliczka                   # the same window
prek run --all-files                         # formatters, linters, ty
uv run --group windows pyinstaller --onedir --windowed --name tabliczka \
  --collect-data tabliczka \
  src/tabliczka/__main__.py                  # the Windows program, built on Windows
uv run --group windows python release/notices.py dist/NOTICES.txt
cp LICENSE dist/LICENSE.txt                  # both go into the installer
ISCC.exe /DAppVersion=$(uv version --short) release/tabliczka.iss  # Inno Setup 6
```

Every pull request adds a towncrier newsfragment,
`newsfragments/<issue>.<type>.rst`, with a type from `[tool.towncrier]` in
`pyproject.toml`. Write it for the parent reading the release notes: what changes
in the program for them, never how the code is built. A change that leaves the
program as it was takes the `misc` type, written for the developer; the release
notes show only its issue link. Releases are cut by the scheduled release workflow
with tbump; never bump the version by hand.

## Architecture

A PySide6 window that drills children on
arithmetic until they stop, then show a score summary. User-facing text is Polish.

Each domain subpackage has `service.py` and `models/` with one class per file. Its
`__init__.py` exports the functions and classes other packages call and lists them
in `__all__`. Across packages, import only from the domain package, its `models` and
`core` constants, for example `from tabliczka.exercises import get_operations`.
Views stay in `ui/`; a domain package holds no view code.

- `core/constants.py` - constants the whole program shares, such as
  `APPLICATION_NAME`.
- `exercises` - one class per operation (`Add`, `Subtract`, `Multiply`, `Divide`,
  `DivideWithRemainder`, `Square`, `Cube`) in `service.py`, satisfying the `Operation`
  protocol, kept as singletons in `OPERATIONS_BY_ID`. Each builds a `Question` whose
  largest number, the sum, minuend, product, dividend or power, is at most
  `largest_number`, and has its own `default_largest_number` and
  the smallest `largest_number` it accepts, `smallest_largest_number`. Multiplication
  and both divisions also keep their factors, divisor and quotient at most an optional
  `largest_factor`, at least their `smallest_largest_factor`; the other operations'
  `smallest_largest_factor` is `None`. The limits of one operation are an
  `OperationLimits` with its `largest_number`, or, only for an operation with factors,
  a `FactorOperationLimits` that adds `largest_factor`. It holds no
  Polish text: a question carries only its `expression`, such as `2+4`, its `answer`
  and, for division with remainder only, its `remainder`.
  `get_operations(operation_ids)`, exported from the package, looks them up.
- `practice` - `Drill(operation_limits, question_count=)` in `drill.py`
  holds the operations, each one's limits by its id and the `Scoreboard`; `drill.questions()` yields its
  questions, `drill.check_answer(question, given_answer)` scores each and
  `drill.summary()` returns the `Summary` of scores, through the stateless functions
  in `service.py`. It knows nothing of the window and never
  decides which operations run.
- `profiles` - `load_profile()` and `save_profile(profile)`, exported from the
  package, keep one `Profile` per user account: the learner's name,
  `operation_limits`, whose keys are the chosen operation ids, and `question_count`. `load_profile()` returns an empty profile,
  with no name and no operations, when none is saved. `service.py` finds the file in
  the account's app data folder with `platformdirs` and rejects one it cannot read
  back; `ProfileRepository` in `repository.py` reads and writes it as JSON, checking
  what it reads with `pydantic` and giving each operation of a file saved with shared
  limits those limits.
- `releases` - `read_release(reply_body)` reads GitHub's reply about the latest
  release, at `LATEST_RELEASE_URL`, into a `Release` with its `version` and
  `page_url`, rejecting any other reply, and `is_newer(release, program_version)`
  compares the versions with `packaging`'s `Version`. It does no networking.
- `__main__.py` - the entry point PyInstaller packages; it opens the window.
- `ui/text.py` - the Polish copy the window shows: each operation's heading in
  `OPERATION_HEADINGS_BY_ID`, the progress, the question, the feedback and the
  summary lines.
- `ui/gui/` - the window, one thing per module. `pages/start.py`, `pages/question.py`
  and `pages/summary.py` hold one page each: `StartPage` returns the name and the
  drill as one `Profile` and is built from one, `QuestionPage` asks one question
  at a time, its digits shown by `question_digits.py`, and reports each answer with its
  `answered` signal, and `SummaryPage`
  shows the summary. `drill_window.py` holds `DrillWindow`, which builds the start
  page from the loaded profile, saves it again at each start, moves between the
  pages and shows the feedback; pages never touch each other's widgets.
  `rich_text.py` colours the feedback and the summary and links the new
  version notice, `text.py` holds the window's own Polish copy, and `application.py`
  holds `main`, which shows any unexpected error in a message. In the packaged program
  only (`sys.frozen`), `main` starts `NewVersionCheck` from `new_version_check.py`,
  which asks GitHub in the background and, for a newer release, has `DrillWindow`
  show the notice above the pages; any failure stays silent. `appearance.py` holds
  the colours, fills them into `stylesheet.qss` and loads the bundled font from
  `fonts/`, and
  `notebook_paper.py` draws `NotebookPaper`, the squared page behind the pages, and
  holds `SquaresLayout`, which every page is laid out with.
  Follow `docs/design.md` in any change to how the window looks.

New drills (printable worksheets and others; see the GitHub issues) should pass
different operations or arguments to `Drill`, not add new question logic; a new
view writes only its own loop over `questions()` and `check_answer()`.
The design rationale is in `.junie/plans/modularise-tabliczka-cli.md`.

Pushing a `v*` tag runs `.github/workflows/windows-release.yml`, which builds
the windowed program on Windows, packs it with `release/tabliczka.iss` into the
installer `tabliczka-setup.exe`, installs it, checks that the installed program
shows its window and publishes the installer in a GitHub Release with that
version's `CHANGES.rst` section. It does all but publishing on every pull request
to `main` too, keeping the installer as the run's artifact. The installer installs
for the current account only; its `AppId` must never change, or a newer version
would not replace the installed one. Beside it in the release go `LICENSE.txt` and
`NOTICES.txt`, also installed with the program, which `release/notices.py` writes
from the locked runtime dependencies and the bundled font; it fails on a new
dependency that ships no licence file. The workflow's steps
are composite actions in `.github/actions/`, whose longer scripts are
`release/test-installer.ps1` and `release/release-notes.sh`.

## Glossary

`docs/glossary.md` holds the domain vocabulary. Harvest it from these surfaces, in
this order:

1. The domain types `Question` and `Operation` in `exercises/models/`.
2. The operation ids, default largest numbers and singletons in
   `exercises/service.py`.
3. `Drill` in `practice/drill.py`, and `Score`, `Scoreboard` and `Summary` in
   `practice/models/`.
4. `Profile` in `profiles/models/`.
5. `Release` in `releases/models/`.
6. The Polish interface copy: headings, feedback and the summary in `ui/text.py`;
   labels and buttons in `ui/gui/text.py`.
7. The window's classes in `ui/gui/` and `ui/gui/pages/`, such as `StartPage`,
   `DrillWindow` and `NewVersionCheck`.

## Published text

- Interface copy, read by the child: everything in `ui/text.py` and
  `ui/gui/text.py`.
- Exception messages, read by the developer: `raise` in `exercises/`,
  `practice/`, `profiles/`, `releases/` and `ui/gui/`.
- Release notes, read by the parent: `newsfragments/*.rst` except `*.misc.rst`,
  built into `CHANGES.rst` and each GitHub Release.
- Developer notes, read by the developer: `newsfragments/*.misc.rst`, kept out of
  the release notes.

## Preserved behaviour

These are deliberate; do not "fix" them without being asked:

- Subtraction asks `(x+y)-x` and division `(x*y):x`, so answers stay positive
  integers within the largest number.
