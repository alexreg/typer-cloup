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


class TyperLiteralChoice(click.Choice[ChoiceValue]):
    """Keep distinct literal choices even when their Python values compare equal."""

    def _normalized_choices(self, ctx: click.Context | None) -> tuple[str, ...]:
        return tuple(self.normalize_choice(choice, ctx) for choice in self.choices)

    def convert(
        self,
        value: Any,
        param: click.Parameter | None,
        ctx: click.Context | None,
    ) -> ChoiceValue:
        normalized = self.normalize_choice(value, ctx)
        for choice, label in zip(
            self.choices, self._normalized_choices(ctx), strict=True
        ):
            if label == normalized:
                return choice
        self.fail(self.get_invalid_choice_message(value, ctx), param, ctx)

    def get_metavar(self, param: click.Parameter, ctx: click.Context) -> str:
        if param.param_type_name == "option" and not getattr(
            param, "show_choices", True
        ):
            labels = tuple(
                dict.fromkeys(
                    click.types.convert_type(type(c)).name.upper() for c in self.choices
                )
            )
        else:
            labels = self._normalized_choices(ctx)
        choices = "|".join(labels)
        if param.required and param.param_type_name == "argument":
            return f"{{{choices}}}"
        return f"[{choices}]"

    def get_missing_message(
        self, param: click.Parameter, ctx: click.Context | None
    ) -> str:
        return "Choose from:\n\t" + ",\n\t".join(self._normalized_choices(ctx))

    def get_invalid_choice_message(self, value: Any, ctx: click.Context | None) -> str:
        labels = ", ".join(map(repr, self._normalized_choices(ctx)))
        if len(self.choices) == 1:
            return f"{value!r} is not {labels}."
        return f"{value!r} is not one of {labels}."


class TyperLiteralTuple(click.Tuple):
    """Show literal choices in tuple metavars instead of a generic type name."""

    def get_metavar(self, param: click.Parameter, ctx: click.Context) -> str:
        labels = []
        for item_type in self.types:
            if isinstance(item_type, TyperLiteralChoice):
                labels.append(item_type.get_metavar(param, ctx)[1:-1])
            else:
                labels.append(item_type.name)
        return f"<{','.join(labels)}>"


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
