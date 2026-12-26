from typing import Annotated, Any, List

import click.types
import pytest

import typer_cloup as typer
from typer_cloup.param_types import SHELL_QUOTED_LIST
from typer_cloup.testing import CliRunner

runner = CliRunner()


def test_typer_parameter_manual_type():
    app = typer.Typer()

    @app.command()
    def main(
        x: Any = typer.Argument(..., type=click.types.INT),
        y: Any = typer.Argument(..., type=click.types.FLOAT),
    ):
        assert isinstance(x, int)
        assert isinstance(y, float)

    result = runner.invoke(app, ["1", "2"])
    assert result.exit_code == 0


@pytest.mark.parametrize("declaration", [typer.Option, typer.Argument])
@pytest.mark.parametrize(
    "converter",
    [lambda value: int(value, 16), click.IntRange(10, 15)],
    ids=["callable", "click-type"],
)
def test_custom_type_preserves_optional_list(declaration, converter):
    app = typer.Typer()
    callback_values = []
    values = []

    def callback(value):
        callback_values.append(value)
        return value

    annotation = Annotated[
        list[int] | None, declaration(type=converter, callback=callback)
    ]

    @app.command()
    def main(items: annotation = None):
        values.append(items)

    result = runner.invoke(app)
    assert result.exit_code == 0, result.output
    assert values == callback_values == [None]

    args = ["10", "11"] if isinstance(converter, click.ParamType) else ["a", "b"]
    if declaration is typer.Option:
        args = ["--items", args[0], "--items", args[1]]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert values == callback_values == [None, [10, 11]]

    args = ["--items", "invalid"] if declaration is typer.Option else ["invalid"]
    result = runner.invoke(app, args)
    assert result.exit_code == 2


def test_custom_type_preserves_optional_tuple():
    app = typer.Typer()
    values = []

    @app.command()
    def main(
        items: Annotated[
            tuple[int, int] | None, typer.Option(type=lambda value: int(value, 16))
        ] = None,
    ):
        values.append(items)

    result = runner.invoke(app)
    assert result.exit_code == 0, result.output
    result = runner.invoke(app, ["--items", "a", "b"])
    assert result.exit_code == 0, result.output
    assert values == [None, (10, 11)]


@pytest.mark.parametrize(
    ("converter", "args", "expected"),
    [
        (click.Tuple([int, str]), ["4", "text"], (4, "text")),
        (typer.ShellQuotedList(), ["'one file' two"], ["one file", "two"]),
    ],
)
def test_explicit_container_types_override_annotation(converter, args, expected):
    app = typer.Typer()
    values = []

    @app.command()
    def main(items: Annotated[list[str], typer.Argument(type=converter)]):
        values.append(items)

    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert values == [expected]


def test_typer_unprocessed():
    app = typer.Typer()

    @app.command()
    def main(name: Any):
        assert isinstance(name, bytes) and name == b"\xa1"

    result = runner.invoke(app, [b"\xa1"])
    assert result.exit_code == 0


def test_shell_quoted_list():
    assert repr(SHELL_QUOTED_LIST) == "SHELL-QUOTED LIST"
    assert SHELL_QUOTED_LIST.convert(None, None, None) is None
    assert SHELL_QUOTED_LIST.convert(["foo", "bar"], None, None) == ["foo", "bar"]


def test_typer_shell_quoted_list():
    app = typer.Typer()

    @app.command()
    def main(
        names: List[str] = typer.Argument(..., shell_quoted_list=True, envvar="NAMES"),
    ):
        for name in names:
            typer.echo(f"Hello {name}")

    result = runner.invoke(app, ["'Joe Bloggs' Camila"])
    assert "Hello Joe Bloggs" in result.stdout
    assert "Hello Camila" in result.stdout

    runner.env["NAMES"] = "'Joe Bloggs' Camila"
    result = runner.invoke(app)
    assert "Hello Joe Bloggs" in result.stdout
    assert "Hello Camila" in result.stdout
