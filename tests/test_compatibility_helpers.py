import os
from pathlib import Path

import click
import pytest

import typer_cloup as typer
from tests.conftest import isolate_subprocess_coverage
from typer_cloup.core import TyperOption, _split_opt
from typer_cloup.testing import CliRunner


@pytest.mark.parametrize(
    ("option", "expected"),
    [("value", ("", "value")), ("--value", ("--", "value")), ("-v", ("-", "v"))],
)
def test_split_option_prefix(option, expected):
    assert _split_opt(option) == expected


def test_metavar_with_legacy_click_signature(monkeypatch):
    monkeypatch.setattr(click.Option, "make_metavar", lambda self: "VALUE")
    assert TyperOption(["--value"]).make_metavar() == "VALUE"


def test_unsupported_union_is_rejected():
    app = typer.Typer()

    @app.command()
    def main(
        value: int | str,
    ):  # pragma: no cover - invalid declarations must not execute.
        pytest.fail("Unsupported union reached callback")

    with pytest.raises(AssertionError, match="Union"):
        CliRunner().invoke(app)


def test_launch_forwards_arguments(monkeypatch):
    calls = []

    def launch(url, wait, locate):
        calls.append((url, wait, locate))
        return 7

    monkeypatch.setattr(click, "launch", launch)
    assert typer.launch("file.txt", wait=True, locate=True) == 7
    assert calls == [("file.txt", True, True)]


def test_coverage_fixture_cleans_its_temporary_directory(monkeypatch):
    monkeypatch.delenv("COVERAGE_FILE", raising=False)
    monkeypatch.setattr("tests.conftest.Coverage.current", lambda: None)
    fixture = isolate_subprocess_coverage.__wrapped__()
    next(fixture)
    output = Path(os.environ["COVERAGE_FILE"])
    assert output.parent.is_dir()
    with pytest.raises(StopIteration):
        next(fixture)
    assert not output.parent.exists()
    assert "COVERAGE_FILE" not in os.environ
