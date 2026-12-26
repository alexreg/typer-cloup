import shlex
from collections.abc import Sequence
from enum import Enum
from typing import Any, Optional, TypeVar

import click

ChoiceValue = TypeVar("ChoiceValue")


class TyperChoice(click.Choice[ChoiceValue]):
    def normalize_choice(self, choice: Any, ctx: click.Context | None) -> str:
        # Click 8.2 normalizes Enum names; Typer accepts their values instead.
        value = str(choice.value) if isinstance(choice, Enum) else str(choice)
        if ctx is not None and ctx.token_normalize_func is not None:
            value = ctx.token_normalize_func(value)
        if not self.case_sensitive:
            value = value.casefold()
        return value


class ShellQuotedList(click.ParamType[list[str] | None, str | list[str] | None]):
    """A Click parameter type that splits strings using `shlex.split()`.

    Quoted substrings stay together as individual items. Existing lists and
    `None` pass through unchanged. This parses shell-style quoting without
    executing a shell command.
    """

    name = "shell-quoted-list"

    def convert(
        self,
        value: str | list[str] | None,
        param: Optional["click.Parameter"],
        ctx: Optional["click.Context"],
    ) -> list[str] | None:
        if value is None:
            return None
        elif isinstance(value, list):
            return value

        return shlex.split(value)

    def split_envvar_value(self, rv: str) -> Sequence[str]:
        return rv  # pragma: no cover

    def __repr__(self) -> str:
        return "SHELL-QUOTED LIST"


SHELL_QUOTED_LIST = ShellQuotedList()
