from typing import Annotated, Literal

import pytest

import typer_cloup as typer
from docs_src.parameter_types.enum import tutorial003
from typer_cloup.testing import CliRunner

runner = CliRunner()


def test_documented_annotated_choices():
    app = typer.Typer()
    app.command()(tutorial003.main)

    for args, expected in [([], "simple"), (["--network", "conv"], "conv")]:
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.output
        assert result.output == f"Training neural network of type: {expected}\n"

    result = runner.invoke(app, ["--network", "capsule"])
    assert result.exit_code == 2
    assert "Invalid value for '--network'" in result.output
    for choice in ["simple", "conv", "lstm"]:
        assert choice in result.output

    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "--network [simple|conv|lstm]" in result.output
    assert "[default: simple]" in result.output


def test_integer_argument_choices():
    app = typer.Typer()
    values = []

    @app.command()
    def main(level: Literal[1, 2] = typer.Argument(...)):
        values.append(level)

    result = runner.invoke(app, ["2"])
    assert result.exit_code == 0, result.output
    assert values == [2]
    assert type(values[0]) is int

    result = runner.invoke(app, ["3"])
    assert result.exit_code == 2
    assert "Invalid value" in result.output
    assert values == [2]

    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "{1|2}" in result.output


@pytest.mark.parametrize("case_sensitive", [True, False])
def test_choice_case_sensitivity(case_sensitive):
    app = typer.Typer()
    values = []

    @app.command()
    def main(
        size: Literal["Large", "small"] = typer.Option(
            ..., case_sensitive=case_sensitive
        ),
    ):
        values.append(size)

    result = runner.invoke(app, ["--size", "large"])
    assert result.exit_code == (2 if case_sensitive else 0), result.output
    assert values == ([] if case_sensitive else ["Large"])

    result = runner.invoke(app, ["--size", "Large"])
    assert result.exit_code == 0, result.output
    assert values[-1] == "Large"


def test_optional_choices():
    app = typer.Typer()
    values = []

    @app.command()
    def main(size: Literal["small", "large"] | None = None):
        values.append(size)

    result = runner.invoke(app)
    assert result.exit_code == 0, result.output
    assert values == [None]

    result = runner.invoke(app, ["--size", "large"])
    assert result.exit_code == 0, result.output
    assert values == [None, "large"]


def test_equal_literal_values_keep_distinct_types():
    app = typer.Typer()
    values = []

    @app.command()
    def main(value: Literal[1, True]):
        values.append(value)

    for argument, expected in [("1", 1), ("True", True)]:
        result = runner.invoke(app, [argument])
        assert result.exit_code == 0, result.output
        assert values[-1] == expected
        assert type(values[-1]) is type(expected)

    result = runner.invoke(app, ["--help"])
    assert "{1|True}" in result.output


def test_literal_items_in_list_and_tuple():
    app = typer.Typer()
    values = []

    @app.command()
    def main(
        levels: list[Literal[1, 2]],
        pair: Annotated[
            tuple[Literal["A", "B"], int], typer.Option(case_sensitive=False)
        ],
    ):
        values.append((levels, pair))

    result = runner.invoke(app, ["1", "2", "--pair", "a", "3"])
    assert result.exit_code == 0, result.output
    assert values == [([1, 2], ("A", 3))]

    result = runner.invoke(app, ["1", "3", "--pair", "a", "3"])
    assert result.exit_code == 2
    result = runner.invoke(app, ["1", "--pair", "c", "3"])
    assert result.exit_code == 2

    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0, result.output
    assert "LEVELS:{1|2}..." in result.output
    assert "--pair <a|b,integer>..." in result.output


def test_shell_quoted_literal_list():
    app = typer.Typer()
    values = []

    @app.command()
    def main(
        items: Annotated[
            list[Literal["one item", "two"]],
            typer.Argument(shell_quoted_list=True),
        ],
    ):
        values.append(items)

    result = runner.invoke(app, ["'one item' two"])
    assert result.exit_code == 0, result.output
    assert values == [["one item", "two"]]

    result = runner.invoke(app, ["invalid"])
    assert result.exit_code == 2
