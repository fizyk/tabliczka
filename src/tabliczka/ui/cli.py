"""Command line for the arithmetic drills."""

from collections.abc import Callable, Sequence
from contextlib import suppress

import click
from click import Abort

from tabliczka.exercises import get_operations
from tabliczka.exercises.models import Operation
from tabliczka.practice import Drill
from tabliczka.practice.models import Score, Summary
from tabliczka.ui.text import (
    CORRECT_FEEDBACK,
    OPERATION_HEADINGS_BY_ID,
    SUMMARY_HEADING,
    correct_count,
    greeting,
    question_text,
    wrong_count,
    wrong_feedback,
)

STOP_WORD = "koniec"
REMAINDER_PROMPT = "Ile reszty?"

OPERATION_IDS_BY_NAME = {
    "dodawanie": "add",
    "odejmowanie": "subtract",
    "mnozenie": "multiplication",
    "dzielenie": "division",
    "dzielenie-z-reszta": "division_with_remainder",
    "kwadraty": "square",
    "szesciany": "cube",
}


class LearnerAnswer(click.ParamType):
    """What the learner types in answer: a whole number, or the stop word."""

    name = "answer"

    def convert(
        self, value: object, param: click.Parameter | None, ctx: click.Context | None
    ) -> int | None:
        """Return the typed number, or ``None`` for the stop word."""
        if isinstance(value, int):
            return value
        text = str(value).strip()
        if text.lower() == STOP_WORD:
            return None
        try:
            return int(text)
        except ValueError:
            self.fail(f"Wpisz liczbę albo „{STOP_WORD}”.", param, ctx)


LEARNER_ANSWER = LearnerAnswer()


def print_score(score: Score) -> None:
    """Print the correct count, then the wrong count when there are wrong answers."""
    click.echo(click.style(correct_count(score), fg="green"))
    if score.wrong:
        click.echo(click.style(wrong_count(score), fg="red"))


def print_summary(summary: Summary) -> None:
    """Print the totals, then the score of each operation."""
    click.echo("\n")
    click.echo("=" * 20)
    click.echo(SUMMARY_HEADING)
    print_score(summary.total)
    click.echo("=" * 20)

    for index, (operation_id, score) in enumerate(summary.scores.items()):
        if index:
            click.echo("=" * 20)
        click.echo(f"{OPERATION_HEADINGS_BY_ID[operation_id]}:")
        print_score(score)


def run_drill(
    operation_ids: Sequence[str],
    *,
    largest_number: int | None = None,
    largest_factor: int | None = None,
    question_count: int | None = None,
) -> None:
    """Ask questions until the learner stops, aborts or answers ``question_count``.

    Then print the summary.
    """
    drill = Drill(
        operation_ids,
        largest_number=largest_number,
        largest_factor=largest_factor,
        question_count=question_count,
    )
    click.echo(f"Wpisz „{STOP_WORD}”, żeby zakończyć.")
    with suppress(Abort):
        for question in drill.questions():
            given_answer = click.prompt(question_text(question), type=LEARNER_ANSWER)
            if given_answer is None:
                break
            given_remainder = None
            if question.remainder is not None:
                given_remainder = click.prompt(REMAINDER_PROMPT, type=LEARNER_ANSWER)
                if given_remainder is None:
                    break
            if drill.check_answer(
                question, given_answer, given_remainder=given_remainder
            ):
                click.echo(click.style(CORRECT_FEEDBACK, fg="green"))
            else:
                click.echo(click.style(wrong_feedback(question), fg="red"))
    print_summary(drill.summary())


def drill_options[CommandFunction: Callable[..., None]](
    command: CommandFunction,
) -> CommandFunction:
    """Add the largest number and the number of questions to a drill command."""
    command = click.option(
        "--max",
        "largest_number",
        type=click.IntRange(min=2),
        help="Ustala największą liczbę w pytaniach (sumę, odjemną, iloczyn, "
        "dzielną albo potęgę); "
        "domyślnie 20 przy dodawaniu i odejmowaniu, 125 przy sześcianach, "
        "a 100 przy pozostałych działaniach.",
    )(command)
    return click.option(
        "--pytania",
        "question_count",
        type=click.IntRange(min=1),
        help="Ustala, ile pytań padnie przed wynikiem; bez tej opcji ćwiczenie "
        "trwa do wpisania „koniec”.",
    )(command)


largest_factor_option = click.option(
    "--max-czynnik",
    "largest_factor",
    type=click.IntRange(min=1),
    help="Ustala największy czynnik w mnożeniu, "
    "a w dzieleniu największy dzielnik i iloraz; "
    "bez tej opcji ogranicza je tylko --max.",
)


def chosen_operation_ids(
    context: click.Context, parameter: click.Parameter, names: tuple[str, ...]
) -> list[str]:
    """Return the ids of the chosen operations, rejecting one chosen twice."""
    if len(set(names)) != len(names):
        raise click.BadParameter("Każde działanie wybierz tylko raz.")
    return [OPERATION_IDS_BY_NAME[name] for name in names]


@click.group(
    invoke_without_command=True,
    help="Wita ucznia i uruchamia ćwiczenie. O brakujące imię lub ćwiczenie "
    "program zapyta.",
)
@click.option(
    "--imie",
    "name",
    prompt="Jak masz na imię?",
    help="Imię ucznia do powitania. Jeśli go brak, program o nie zapyta.",
)
@click.pass_context
def main(context: click.Context, name: str) -> None:
    """Greet the learner by name, then run the drill, asking which when missing."""
    click.echo(greeting(name))
    if context.invoked_subcommand is None:
        drill = click.prompt("Co ćwiczymy?", type=click.Choice(list(main.commands)))
        context.invoke(main.commands[drill])


@main.command(help="Ćwiczy dodawanie i odejmowanie.")
@drill_options
def dodawanie(largest_number: int | None, question_count: int | None) -> None:
    """Drill addition and subtraction."""
    click.echo("Nauczymy się dodawania i odejmowania!")
    run_drill(
        ["add", "subtract"],
        largest_number=largest_number,
        question_count=question_count,
    )


@main.command(help="Ćwiczy mnożenie i dzielenie.")
@drill_options
@largest_factor_option
def mnozenie(
    largest_number: int | None, largest_factor: int | None, question_count: int | None
) -> None:
    """Drill multiplication and division."""
    click.echo("Nauczymy się tabliczki mnożenia i dzielenia!")
    run_drill(
        ["multiplication", "division"],
        largest_number=largest_number,
        largest_factor=largest_factor,
        question_count=question_count,
    )


@main.command(help="Ćwiczy wybrane działania, domyślnie wszystkie.")
@click.option(
    "--dzialanie",
    "operation_ids",
    type=click.Choice(list(OPERATION_IDS_BY_NAME)),
    multiple=True,
    callback=chosen_operation_ids,
    help="Wybiera działanie do ćwiczenia; podaj kilka razy, żeby ćwiczyć kilka, "
    "a bez tej opcji program ćwiczy wszystkie.",
)
@drill_options
@largest_factor_option
def cwiczenie(
    operation_ids: Sequence[str],
    largest_number: int | None,
    largest_factor: int | None,
    question_count: int | None,
) -> None:
    """Drill the chosen operations, all of them when none is chosen."""
    operation_ids = operation_ids or list(OPERATION_IDS_BY_NAME.values())
    operations = get_operations(operation_ids)
    smallest = max(operation.smallest_largest_number for operation in operations)
    if largest_number is not None and largest_number < smallest:
        raise click.BadParameter(
            f"Przy wybranych działaniach podaj co najmniej {smallest}.",
            param_hint="'--max'",
        )
    if largest_factor is not None:
        check_largest_factor(operations, largest_factor)
    click.echo("Ćwiczymy wybrane działania!")
    run_drill(
        operation_ids,
        largest_number=largest_number,
        largest_factor=largest_factor,
        question_count=question_count,
    )


def check_largest_factor(operations: Sequence[Operation], largest_factor: int) -> None:
    """Reject a largest factor the chosen operations would ignore or cannot use."""
    smallest_largest_factors = [
        operation.smallest_largest_factor
        for operation in operations
        if operation.smallest_largest_factor is not None
    ]
    if not smallest_largest_factors:
        raise click.BadParameter(
            "Wybrane działania nie mają czynników. "
            "Pomiń tę opcję albo wybierz mnożenie, dzielenie lub dzielenie z resztą.",
            param_hint="'--max-czynnik'",
        )
    smallest = max(smallest_largest_factors)
    if largest_factor < smallest:
        raise click.BadParameter(
            f"Przy wybranych działaniach podaj co najmniej {smallest}.",
            param_hint="'--max-czynnik'",
        )
