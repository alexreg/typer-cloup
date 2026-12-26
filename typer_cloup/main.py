import inspect
from collections.abc import Callable, Iterable, Sequence
from copy import copy
from datetime import datetime
from enum import Enum
from functools import update_wrapper
from importlib import import_module
from pathlib import Path
from types import ModuleType, UnionType
from typing import (
    TYPE_CHECKING,
    Annotated,
    Any,
    Literal,
    Union,
    cast,
    get_args,
    get_origin,
)
from uuid import UUID

import click
import cloup
from annotated_doc import Doc

try:
    docstring_parser: ModuleType | None = import_module("docstring_parser")
except ImportError:  # pragma: no cover
    docstring_parser = None

from .core import TyperArgument, TyperCommand, TyperGroup, TyperOption
from .models import (
    AnyType,
    ArgumentInfo,
    CommandFunctionType,
    CommandInfo,
    Default,
    DefaultPlaceholder,
    FileBinaryRead,
    FileBinaryWrite,
    FileText,
    FileTextWrite,
    NoneType,
    OptionInfo,
    ParameterInfo,
    ParamMeta,
    Required,
    TyperInfo,
)
from .param_types import (
    SHELL_QUOTED_LIST,
    ShellQuotedList,
    TyperChoice,
    TyperLiteralChoice,
    TyperLiteralTuple,
)
from .utils import get_params_from_function

if TYPE_CHECKING:  # pragma: no cover
    from cloup.constraints import BoundConstraintSpec


class Typer:
    """
    `Typer` main class, the main entrypoint to use Typer.

    Read more in the
    [Typer docs for First Steps](/tutorial/first-steps.md).

    ## Example

    ```python
    import typer_cloup as typer

    app = typer.Typer()
    ```
    """

    def __init__(
        self,
        *,
        name: Annotated[
            str | None,
            Doc(
                """
                The name of this application. Mostly used to set the name for
                [subcommands](/tutorial/subcommands/index.md), in which case it can be
                overridden by `add_sub(name=...)`.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(name="users")
                ```
                """
            ),
        ] = Default(None),
        cls: Annotated[
            type[TyperGroup] | None,
            Doc(
                """
                The class of this app. Mainly used when
                [using the Click library underneath](/tutorial/using-click.md). Can
                usually be left at the default value `None`. Otherwise, should be a
                subtype of `TyperGroup`.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(cls=typer.TyperGroup)
                ```
                """
            ),
        ] = Default(None),
        invoke_without_command: Annotated[
            bool,
            Doc(
                """
                By setting this to `True`, you can make sure a callback is executed even
                when no subcommand is provided.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(invoke_without_command=True)
                ```
                """
            ),
        ] = Default(False),
        no_args_is_help: Annotated[
            bool,
            Doc(
                """
                If this is set to `True`, running a command without any arguments will
                automatically show the help page.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(no_args_is_help=True)
                ```
                """
            ),
        ] = Default(False),
        subcommand_metavar: Annotated[
            str | None,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                How to represent the subcommand argument in help.
                """
            ),
        ] = Default(None),
        chain: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                Allow passing more than one subcommand argument.
                """
            ),
        ] = Default(False),
        result_callback: Annotated[
            Callable[..., Any] | None,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                A function to call after the group's and subcommand's callbacks.
                """
            ),
        ] = Default(None),
        align_sections: Annotated[
            bool | None,
            Doc(
                """
                Align definition columns across Cloup command help sections.
                """
            ),
        ] = Default(None),
        show_subcommand_aliases: Annotated[
            bool | None,
            Doc(
                """
                Show command aliases alongside canonical command names in help.
                """
            ),
        ] = Default(None),
        # Command
        aliases: Annotated[
            Iterable[str] | None,
            Doc(
                """
                Additional names when this application is registered as a subgroup.
                """
            ),
        ] = Default(None),
        section: Annotated[
            cloup.Section | None,
            Doc(
                """
                Section metadata for the application. Use command-level `section`
                settings to place commands in help sections.
                """
            ),
        ] = Default(None),
        constraints: Annotated[
            Sequence["BoundConstraintSpec"],
            Doc(
                """
                Cloup bound constraints for the group callback's parameters.
                """
            ),
        ] = Default(()),
        context_settings: Annotated[
            dict[Any, Any] | None,
            Doc(
                """
                Pass configurations for the [context](/tutorial/commands/context.md).
                Available configurations can be found in the docs for Cloup's `Context`
                [here](https://cloup.readthedocs.io/en/stable/api.html#cloup.Context).

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(
                    context_settings={"help_option_names": ["-h", "--help"]}
                )
                ```
                """
            ),
        ] = Default(None),
        formatter_settings: Annotated[
            dict[str, Any] | None,
            Doc(
                """
                Cloup help formatter settings for this application.
                """
            ),
        ] = Default(None),
        callback: Annotated[
            Callable[..., Any] | None,
            Doc(
                """
                Add a callback to the main Typer app. Can be overridden with
                `@app.callback()`. See
                [the tutorial about callbacks](/tutorial/commands/callback.md) for more
                details.

                **Example**

                ```python
                import typer_cloup as typer

                def callback():
                    print("Running a command")

                app = typer.Typer(callback=callback)
                ```
                """
            ),
        ] = Default(None),
        help: Annotated[
            str | None,
            Doc(
                """
                Help text for the main Typer app. See
                [the tutorial about name and help](/tutorial/subcommands/name-and-help.md)
                for different ways of setting a command's help, and which one takes
                priority.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(help="Some help.")
                ```
                """
            ),
        ] = Default(None),
        epilog: Annotated[
            str | None,
            Doc(
                """
                Text that will be printed right after the help text.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(epilog="May the force be with you")
                ```
                """
            ),
        ] = Default(None),
        short_help: Annotated[
            str | None,
            Doc(
                """
                A shortened version of the help text that can be used e.g. in the help
                table listing subcommands. When not defined, the normal `help` text will
                be used instead.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(
                    help="A lot of explanation about user management",
                    short_help="user management",
                )
                ```
                """
            ),
        ] = Default(None),
        options_metavar: Annotated[
            str,
            Doc(
                """
                In the example usage string of the help text for a command, the default
                placeholder for various arguments is `[OPTIONS]`. Set `options_metavar`
                to change this into a different string.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(options_metavar="[OPTS]")
                ```
                """
            ),
        ] = Default("[OPTIONS]"),
        add_help_option: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                By default each command registers a `--help` option. This can be
                disabled by this parameter.
                """
            ),
        ] = Default(True),
        hidden: Annotated[
            bool,
            Doc(
                """
                Hide this command from help outputs. `False` by default.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(hidden=True)
                ```
                """
            ),
        ] = Default(False),
        deprecated: Annotated[
            bool,
            Doc(
                """
                Mark this command as being deprecated in the help text. `False` by
                default.

                **Example**

                ```python
                import typer_cloup as typer

                app = typer.Typer(deprecated=True)
                ```
                """
            ),
        ] = Default(False),
        align_option_groups: Annotated[
            bool | None,
            Doc(
                """
                Align definition columns across Cloup option groups.
                """
            ),
        ] = Default(None),
        show_constraints: Annotated[
            bool | None,
            Doc(
                """
                Display Cloup constraint descriptions in help.
                """
            ),
        ] = Default(None),
    ):
        self.info = TyperInfo(
            self,
            name=name,
            cls=cls,
            invoke_without_command=invoke_without_command,
            subcommand_metavar=subcommand_metavar,
            chain=chain,
            result_callback=result_callback,
            align_sections=align_sections,
            show_subcommand_aliases=show_subcommand_aliases,
            aliases=aliases,
            section=section,
            constraints=constraints,
            context_settings=context_settings,
            formatter_settings=formatter_settings,
            callback=callback,
            help=help,
            epilog=epilog,
            short_help=short_help,
            options_metavar=options_metavar,
            add_help_option=add_help_option,
            no_args_is_help=no_args_is_help,
            hidden=hidden,
            deprecated=deprecated,
            align_option_groups=align_option_groups,
            show_constraints=show_constraints,
        )
        self.registered_groups: list[TyperInfo] = []
        self.registered_commands: list[CommandInfo] = []
        self.registered_callback: TyperInfo | None = None

    def callback(
        self,
        name: Annotated[
            str | None,
            Doc(
                """
                Application or command-group name. Sub-app registration can override it;
                a callback can supply an inferred name.
                """
            ),
        ] = Default(None),
        *,
        cls: Annotated[
            type[TyperGroup] | None,
            Doc(
                """
                The class of this app. Mainly used when
                [using the Click library underneath](/tutorial/using-click.md). Can
                usually be left at the default value `None`. Otherwise, should be a
                subtype of `TyperGroup`.
                """
            ),
        ] = Default(None),
        invoke_without_command: Annotated[
            bool,
            Doc(
                """
                By setting this to `True`, you can make sure a callback is executed even
                when no subcommand is provided.
                """
            ),
        ] = Default(False),
        subcommand_metavar: Annotated[
            str | None,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                How to represent the subcommand argument in help.
                """
            ),
        ] = Default(None),
        chain: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                Allow passing more than one subcommand argument.
                """
            ),
        ] = Default(False),
        result_callback: Annotated[
            Callable[..., Any] | None,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                A function to call after the group's and subcommand's callbacks.
                """
            ),
        ] = Default(None),
        # Command
        aliases: Annotated[
            Iterable[str] | None,
            Doc(
                """
                Additional names when this application is registered as a subgroup.
                """
            ),
        ] = Default(None),
        constraints: Annotated[
            Sequence["BoundConstraintSpec"],
            Doc(
                """
                Cloup bound constraints for the group callback's parameters.
                """
            ),
        ] = Default(()),
        context_settings: Annotated[
            dict[Any, Any] | None,
            Doc(
                """
                Pass configurations for the [context](/tutorial/commands/context.md).
                Available configurations can be found in the docs for Cloup's `Context`
                [here](https://cloup.readthedocs.io/en/stable/api.html#cloup.Context).
                """
            ),
        ] = Default(None),
        formatter_settings: Annotated[
            dict[str, Any] | None,
            Doc(
                """
                Cloup help formatter settings for this application.
                """
            ),
        ] = Default(None),
        help: Annotated[
            str | None,
            Doc(
                """
                Help text for the command. See
                [the tutorial about name and help](/tutorial/subcommands/name-and-help.md)
                for different ways of setting a command's help, and which one takes
                priority.
                """
            ),
        ] = Default(None),
        epilog: Annotated[
            str | None,
            Doc(
                """
                Text that will be printed right after the help text.
                """
            ),
        ] = Default(None),
        short_help: Annotated[
            str | None,
            Doc(
                """
                A shortened version of the help text that can be used e.g. in the help
                table listing subcommands. When not defined, the normal `help` text will
                be used instead.
                """
            ),
        ] = Default(None),
        options_metavar: Annotated[
            str,
            Doc(
                """
                In the example usage string of the help text for a command, the default
                placeholder for various arguments is `[OPTIONS]`. Set `options_metavar`
                to change this into a different string. When `None`, the default value
                will be used.
                """
            ),
        ] = Default("[OPTIONS]"),
        add_help_option: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                By default each command registers a `--help` option. This can be
                disabled by this parameter.
                """
            ),
        ] = Default(True),
        no_args_is_help: Annotated[
            bool,
            Doc(
                """
                If this is set to `True`, running a command without any arguments will
                automatically show the help page.
                """
            ),
        ] = Default(False),
        hidden: Annotated[
            bool,
            Doc(
                """
                Hide this command from help outputs. `False` by default.
                """
            ),
        ] = Default(False),
        deprecated: Annotated[
            bool,
            Doc(
                """
                Mark this command as deprecated in the help text. `False` by default.
                """
            ),
        ] = Default(False),
        align_option_groups: Annotated[
            bool | None,
            Doc(
                """
                Align definition columns across Cloup option groups.
                """
            ),
        ] = Default(None),
        show_constraints: Annotated[
            bool | None,
            Doc(
                """
                Display Cloup constraint descriptions in help.
                """
            ),
        ] = Default(None),
    ) -> Callable[[CommandFunctionType], CommandFunctionType]:
        """
        Using the decorator `@app.callback`, you can declare the CLI parameters for the
        main CLI application.

        Read more in the
        [Typer docs for Callbacks](/tutorial/commands/callback.md).

        ## Example

        ```python
        import typer_cloup as typer

        app = typer.Typer()
        state = {"verbose": False}

        @app.callback()
        def main(verbose: bool = False):
            if verbose:
                print("Will write verbose output")
                state["verbose"] = True

        @app.command()
        def delete(username: str):
            # define subcommand
            ...
        ```
        """

        def decorator(f: CommandFunctionType) -> CommandFunctionType:
            info = TyperInfo(
                self,
                name=name,
                cls=cls,
                invoke_without_command=invoke_without_command,
                subcommand_metavar=subcommand_metavar,
                chain=chain,
                result_callback=result_callback,
                aliases=aliases,
                constraints=constraints,
                context_settings=context_settings,
                formatter_settings=formatter_settings,
                callback=f,
                help=help,
                epilog=epilog,
                short_help=short_help,
                options_metavar=options_metavar,
                add_help_option=add_help_option,
                no_args_is_help=no_args_is_help,
                hidden=hidden,
                deprecated=deprecated,
                align_option_groups=align_option_groups,
                show_constraints=show_constraints,
            )
            self.registered_callback = info
            cast(Any, f)._typer_info = self
            return f

        return decorator

    def command(
        self,
        name: Annotated[
            str | None,
            Doc(
                """
                The name of this command.
                """
            ),
        ] = None,
        *,
        cls: Annotated[
            type[TyperCommand] | None,
            Doc(
                """
                The class of this command. Mainly used when
                [using the Click library underneath](/tutorial/using-click.md). Can
                usually be left at the default value `None`. Otherwise, should be a
                subtype of `TyperCommand`.
                """
            ),
        ] = None,
        aliases: Annotated[
            Iterable[str] | None,
            Doc(
                """
                Alternative command names recognized by the parent group.
                """
            ),
        ] = None,
        section: Annotated[
            cloup.Section | None,
            Doc(
                """
                Cloup help section containing this command.
                """
            ),
        ] = None,
        constraints: Annotated[
            Sequence["BoundConstraintSpec"],
            Doc(
                """
                Cloup bound constraints for this command's parameters.
                """
            ),
        ] = (),
        context_settings: Annotated[
            dict[Any, Any] | None,
            Doc(
                """
                Pass configurations for the [context](/tutorial/commands/context.md).
                Available configurations can be found in the docs for Cloup's `Context`
                [here](https://cloup.readthedocs.io/en/stable/api.html#cloup.Context).
                """
            ),
        ] = None,
        formatter_settings: Annotated[
            dict[str, Any] | None,
            Doc(
                """
                Cloup help formatter settings for this application.
                """
            ),
        ] = None,
        help: Annotated[
            str | None,
            Doc(
                """
                Help text for the command. See
                [the tutorial about name and help](/tutorial/subcommands/name-and-help.md)
                for different ways of setting a command's help, and which one takes
                priority.
                """
            ),
        ] = None,
        epilog: Annotated[
            str | None,
            Doc(
                """
                Text that will be printed right after the help text.
                """
            ),
        ] = None,
        short_help: Annotated[
            str | None,
            Doc(
                """
                A shortened version of the help text that can be used e.g. in the help
                table listing subcommands. When not defined, the normal `help` text will
                be used instead.
                """
            ),
        ] = None,
        options_metavar: Annotated[
            str | None,
            Doc(
                """
                In the example usage string of the help text for a command, the default
                placeholder for various arguments is `[OPTIONS]`. Set `options_metavar`
                to change this into a different string. When `None`, the application's
                setting will be used.
                """
            ),
        ] = None,
        add_help_option: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                By default each command registers a `--help` option. This can be
                disabled by this parameter.
                """
            ),
        ] = True,
        no_args_is_help: Annotated[
            bool,
            Doc(
                """
                If this is set to `True`, running a command without any arguments will
                automatically show the help page.
                """
            ),
        ] = False,
        hidden: Annotated[
            bool,
            Doc(
                """
                Hide this command from help outputs. `False` by default.
                """
            ),
        ] = False,
        deprecated: Annotated[
            bool,
            Doc(
                """
                Mark this command as deprecated in the help outputs. `False` by default.
                """
            ),
        ] = False,
        align_option_groups: Annotated[
            bool | None,
            Doc(
                """
                Align definition columns across Cloup option groups.
                """
            ),
        ] = None,
        show_constraints: Annotated[
            bool | None,
            Doc(
                """
                Display Cloup constraint descriptions in help.
                """
            ),
        ] = None,
    ) -> Callable[[CommandFunctionType], CommandFunctionType]:
        """
        Using the decorator `@app.command`, you can define a subcommand of the
        previously defined Typer app.

        Read more in the
        [Typer docs for Commands](/tutorial/commands/index.md).

        ## Example

        ```python
        import typer_cloup as typer

        app = typer.Typer()

        @app.command()
        def create():
            print("Creating user: Hiro Hamada")

        @app.command()
        def delete():
            print("Deleting user: Hiro Hamada")
        ```
        """
        if cls is None:
            cls = TyperCommand

        def decorator(f: CommandFunctionType) -> CommandFunctionType:
            info = CommandInfo(
                name=name,
                cls=cls,
                aliases=aliases,
                section=section,
                constraints=constraints,
                context_settings=context_settings,
                formatter_settings=formatter_settings,
                callback=f,
                help=help,
                epilog=epilog,
                short_help=short_help,
                options_metavar=(
                    self._info_val_str("options_metavar")
                    if options_metavar is None
                    else options_metavar
                ),
                add_help_option=add_help_option,
                no_args_is_help=no_args_is_help,
                hidden=hidden,
                deprecated=deprecated,
                align_option_groups=align_option_groups,
                show_constraints=show_constraints,
            )
            self.registered_commands.append(info)
            cast(Any, f)._command_info = info
            return f

        return decorator

    def add_sub(
        self,
        typer_instance: Annotated[
            "Typer",
            Doc(
                """
                Application to include as a subgroup or merge into this application's
                commands.
                """
            ),
        ],
        *,
        name: Annotated[
            str | None,
            Doc(
                """
                The name of this subcommand. See
                [the tutorial about name and help](/tutorial/subcommands/name-and-help.md)
                for different ways of setting a command's name, and which one takes
                priority.
                """
            ),
        ] = Default(None),
        cls: Annotated[
            type[TyperGroup] | None,
            Doc(
                """
                The class of this subcommand. Mainly used when
                [using the Click library underneath](/tutorial/using-click.md). Can
                usually be left at the default value `None`. Otherwise, should be a
                subtype of `TyperGroup`.
                """
            ),
        ] = Default(None),
        invoke_without_command: Annotated[
            bool,
            Doc(
                """
                By setting this to `True`, you can make sure a callback is executed even
                when no subcommand is provided.
                """
            ),
        ] = Default(False),
        subcommand_metavar: Annotated[
            str | None,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                How to represent the subcommand argument in help.
                """
            ),
        ] = Default(None),
        chain: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                Allow passing more than one subcommand argument.
                """
            ),
        ] = Default(False),
        result_callback: Annotated[
            Callable[..., Any] | None,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                A function to call after the group's and subcommand's callbacks.
                """
            ),
        ] = Default(None),
        # Command
        aliases: Annotated[
            Iterable[str] | None,
            Doc(
                """
                Additional names when this application is registered as a subgroup.
                """
            ),
        ] = Default(None),
        section: Annotated[
            cloup.Section | None,
            Doc(
                """
                Section metadata for the application. Use command-level `section`
                settings to place commands in help sections.
                """
            ),
        ] = Default(None),
        constraints: Annotated[
            Sequence["BoundConstraintSpec"],
            Doc(
                """
                Cloup bound constraints for the group callback's parameters.
                """
            ),
        ] = Default(()),
        context_settings: Annotated[
            dict[Any, Any] | None,
            Doc(
                """
                Pass configurations for the [context](/tutorial/commands/context.md).
                Available configurations can be found in the docs for Cloup's `Context`
                [here](https://cloup.readthedocs.io/en/stable/api.html#cloup.Context).
                """
            ),
        ] = Default(None),
        formatter_settings: Annotated[
            dict[str, Any] | None,
            Doc(
                """
                Cloup help formatter settings for this application.
                """
            ),
        ] = Default(None),
        callback: Annotated[
            Callable[..., Any] | None,
            Doc(
                """
                Add a callback to this app. See
                [the tutorial about callbacks](/tutorial/commands/callback.md) for more
                details.
                """
            ),
        ] = Default(None),
        help: Annotated[
            str | None,
            Doc(
                """
                Help text for the subcommand. See
                [the tutorial about name and help](/tutorial/subcommands/name-and-help.md)
                for different ways of setting a command's help, and which one takes
                priority.
                """
            ),
        ] = Default(None),
        epilog: Annotated[
            str | None,
            Doc(
                """
                Text that will be printed right after the help text.
                """
            ),
        ] = Default(None),
        short_help: Annotated[
            str | None,
            Doc(
                """
                A shortened version of the help text that can be used e.g. in the help
                table listing subcommands. When not defined, the normal `help` text will
                be used instead.
                """
            ),
        ] = Default(None),
        options_metavar: Annotated[
            str,
            Doc(
                """
                In the example usage string of the help text for a command, the default
                placeholder for various arguments is `[OPTIONS]`. Set `options_metavar`
                to change this into a different string. When `None`, the default value
                will be used.
                """
            ),
        ] = Default("[OPTIONS]"),
        add_help_option: Annotated[
            bool,
            Doc(
                """
                **Note**: you probably shouldn't use this parameter, it is inherited
                from Click and supported for compatibility.

                ---

                By default each command registers a `--help` option. This can be
                disabled by this parameter.
                """
            ),
        ] = Default(True),
        no_args_is_help: Annotated[
            bool,
            Doc(
                """
                If this is set to `True`, running a command without any arguments will
                automatically show the help page.
                """
            ),
        ] = Default(False),
        hidden: Annotated[
            bool,
            Doc(
                """
                Hide this command from help outputs. `False` by default.
                """
            ),
        ] = Default(False),
        deprecated: Annotated[
            bool,
            Doc(
                """
                Mark this command as deprecated in the help outputs. `False` by default.
                """
            ),
        ] = Default(False),
        align_option_groups: Annotated[
            bool | None,
            Doc(
                """
                Align definition columns across Cloup option groups.
                """
            ),
        ] = Default(None),
        show_constraints: Annotated[
            bool | None,
            Doc(
                """
                Display Cloup constraint descriptions in help.
                """
            ),
        ] = Default(None),
    ) -> None:
        """
        Add subcommands to the main app using `app.add_sub()`. Subcommands may be
        defined in separate modules, ensuring clean separation of code by functionality.

        Read more in the
        [Typer docs for subcommands](/tutorial/subcommands/add-typer.md).

        ## Example

        ```python
        import typer_cloup as typer

        from .add import app as add_app
        from .delete import app as delete_app

        app = typer.Typer()

        app.add_sub(add_app)
        app.add_sub(delete_app)
        ```

        A child with no resolved name contributes commands directly to the parent.
        Use `name=""` to force merging; a child callback is then ignored with a
        warning. Included commands replace existing commands with the same name.
        Named groups inside a merged application remain subgroups.
        """
        self.registered_groups.append(
            TyperInfo(
                typer_instance,
                name=name,
                cls=cls,
                invoke_without_command=invoke_without_command,
                no_args_is_help=no_args_is_help,
                subcommand_metavar=subcommand_metavar,
                chain=chain,
                result_callback=result_callback,
                aliases=aliases,
                section=section,
                constraints=constraints,
                context_settings=context_settings,
                formatter_settings=formatter_settings,
                callback=callback,
                help=help,
                epilog=epilog,
                short_help=short_help,
                options_metavar=options_metavar,
                add_help_option=add_help_option,
                hidden=hidden,
                deprecated=deprecated,
                show_constraints=show_constraints,
                align_option_groups=align_option_groups,
            )
        )

    def invoke(
        self,
        callback: Annotated[
            Callable[..., Any],
            Doc(
                """
                Registered command function to invoke.
                """
            ),
        ],
        *args: Annotated[
            Any,
            Doc(
                """
                Positional arguments forwarded to Click.
                """
            ),
        ],
        **kwargs: Annotated[
            Any,
            Doc(
                """
                Keyword arguments forwarded to Click.
                """
            ),
        ],
    ) -> Any:
        """Invoke a registered command from an active Click context.

        Returns:
            The command callback's return value.

        Raises:
            TypeError: The callback is not registered as a command.
        """
        info = getattr(callback, "_command_info", None)
        if not info:
            raise TypeError("callback is not a command")

        command = get_command_from_info(info)

        ctx = click.get_current_context()
        return ctx.invoke(command, *args, **kwargs)

    def forward(
        self,
        callback: Annotated[
            Callable[..., Any],
            Doc(
                """
                Registered command function to invoke.
                """
            ),
        ],
        *args: Annotated[
            Any,
            Doc(
                """
                Positional arguments forwarded to Click.
                """
            ),
        ],
        **kwargs: Annotated[
            Any,
            Doc(
                """
                Keyword arguments forwarded to Click.
                """
            ),
        ],
    ) -> Any:
        """Invoke a registered command using values from the active context.

        Explicit keyword arguments take precedence over forwarded context values.

        Returns:
            The command callback's return value.

        Raises:
            TypeError: The callback is not registered as a command.
        """
        info = getattr(callback, "_command_info", None)
        if not info:
            raise TypeError("callback is not a command")

        command = get_command_from_info(info)

        ctx = click.get_current_context()
        return ctx.forward(command, *args, **kwargs)

    def __call__(
        self,
        *args: Annotated[
            Any,
            Doc(
                """
                Positional arguments forwarded to the generated Click command.
                """
            ),
        ],
        **kwargs: Annotated[
            Any,
            Doc(
                """
                Keyword arguments forwarded to the generated Click command, such as
                `args`, `prog_name`, and `standalone_mode`.
                """
            ),
        ],
    ) -> Any:
        """Build and execute this application through Click.

        By default, this exits the process. Set `standalone_mode=False` to
        return the command callback's result and let exceptions propagate.

        Returns:
            The command callback's result when `standalone_mode=False`.
        """
        return get_command(self)(*args, **kwargs)

    def _info_val_str(self, name: str) -> str:
        val = getattr(self.info, name)
        val_str = val.value if isinstance(val, DefaultPlaceholder) else val
        assert isinstance(val_str, str)
        return val_str


def process_help_text(command: click.Command) -> None:
    if not docstring_parser:  # pragma: no cover
        return None

    if command.help is None:
        return

    docstring = docstring_parser.parse(command.help)

    if docstring.short_description:
        command.help = docstring.short_description
        if docstring.long_description:
            command.help += "\n\n" + docstring.long_description

    for doc_param in docstring.params:
        param = next(
            (param for param in command.params if param.name == doc_param.arg_name),
            None,
        )

        help = doc_param.description
        if help is not None:
            help = help.replace("\n", " ")

        if isinstance(param, click.Option):
            if not param.help:
                param.help = help
        elif isinstance(param, TyperArgument):
            if not param.help:
                param.help = help


def get_group(typer_instance: Typer) -> click.Group:
    group = get_group_from_info(TyperInfo(typer_instance))
    return group


def get_command(typer_instance: Typer) -> click.Command:
    if (
        typer_instance.registered_callback
        or typer_instance.info.callback
        or typer_instance.registered_groups
        or len(typer_instance.registered_commands) > 1
    ):
        # Create a Group
        return cast(click.Command, get_group(typer_instance))
    elif len(typer_instance.registered_commands) == 1:
        # Create a single Command
        single_command = typer_instance.registered_commands[0]

        if not single_command.context_settings and not isinstance(
            typer_instance.info.context_settings, DefaultPlaceholder
        ):
            single_command.context_settings = typer_instance.info.context_settings

        return get_command_from_info(single_command)
    raise AssertionError(
        "Could not get a command for this Typer instance"
    )  # pragma: no cover


def get_group_name(typer_info: TyperInfo) -> str | None:
    if typer_info.callback:
        # Priority 1: Callback passed in app.add_sub()
        return get_command_name(cast(Any, typer_info.callback).__name__)
    if typer_info.typer_instance:
        registered_callback = typer_info.typer_instance.registered_callback
        if registered_callback:
            if registered_callback.callback:
                # Priority 2: Callback passed in @subapp.callback()
                return get_command_name(
                    cast(Any, registered_callback.callback).__name__
                )
        if typer_info.typer_instance.info.callback:
            return get_command_name(
                cast(Any, typer_info.typer_instance.info.callback).__name__
            )
    return None


def solve_typer_info_help(typer_info: TyperInfo) -> str:
    # Priority 1: Explicit value was set in app.add_sub()
    if not isinstance(typer_info.help, DefaultPlaceholder):
        return inspect.cleandoc(typer_info.help or "")

    typer_instance = typer_info.typer_instance
    if isinstance(typer_instance, DefaultPlaceholder):
        typer_instance = None
    registered_callback = (
        typer_instance.registered_callback if typer_instance is not None else None
    )

    # Priority 2: Explicit value was set in sub_app.callback()
    if registered_callback is not None:
        callback_help = registered_callback.help
        if not isinstance(callback_help, DefaultPlaceholder):
            return inspect.cleandoc(callback_help or "")
    # Priority 3: Explicit value was set in sub_app = typer.Typer()
    if typer_instance is not None:
        instance_help = typer_instance.info.help
        if not isinstance(instance_help, DefaultPlaceholder):
            return inspect.cleandoc(instance_help or "")
    # Priority 4: Implicit inference from callback docstring in app.add_sub()
    if typer_info.callback:
        doc = inspect.getdoc(typer_info.callback)
        if doc:
            return doc
    # Priority 5: Implicit inference from callback docstring in @app.callback()
    if registered_callback is not None:
        callback = registered_callback.callback
        if not isinstance(callback, DefaultPlaceholder):
            doc = inspect.getdoc(callback or "")
            if doc:
                return doc
    # Priority 6: Implicit inference from callback docstring in typer.Typer()
    if typer_instance is not None:
        instance_callback = typer_instance.info.callback
        if not isinstance(instance_callback, DefaultPlaceholder):
            doc = inspect.getdoc(instance_callback)
            if doc:
                return doc
    # Value not set, use the default
    return typer_info.help.value


def solve_typer_info_defaults(typer_info: TyperInfo) -> TyperInfo:
    values: dict[str, Any] = {}
    name = None
    for name, value in typer_info.__dict__.items():
        # Priority 1: Value was set in app.add_sub()
        if not isinstance(value, DefaultPlaceholder):
            values[name] = value
            continue
        # Priority 2: Value was set in @subapp.callback()
        try:
            callback_value = getattr(
                getattr(typer_info.typer_instance, "registered_callback", None),
                name,
            )
            if not isinstance(callback_value, DefaultPlaceholder):
                values[name] = callback_value
                continue
        except AttributeError:
            pass
        # Priority 3: Value set in subapp = typer.Typer()
        try:
            instance_value = getattr(typer_info.typer_instance.info, name)  # type: ignore
            if not isinstance(instance_value, DefaultPlaceholder):
                values[name] = instance_value
                continue
        except AttributeError:
            pass
        # Value not set, use the default
        values[name] = value.value
    if values["name"] is None:
        values["name"] = get_group_name(typer_info)
    values["help"] = solve_typer_info_help(typer_info)
    return TyperInfo(**values)


def get_group_from_info(group_info: TyperInfo) -> click.Group:
    assert group_info.typer_instance, (
        "A Typer instance is needed to generate a Click Group"
    )
    commands: dict[str, click.Command] = {}
    # Build sections without mutating the registered section objects.
    sections: dict[cloup.Section, cloup.Section] = {}
    for command_info in group_info.typer_instance.registered_commands:
        command = get_command_from_info(command_info=command_info)
        if command.name:
            commands[command.name] = command
            if isinstance(command, cloup.Command) and command_info.section is not None:
                if command_info.section not in sections:
                    section = copy(command_info.section)
                    section.commands = command_info.section.commands.copy()
                    sections[command_info.section] = section
                section = sections[command_info.section]
                section.add_command(command, command.name)
    for sub_group_info in group_info.typer_instance.registered_groups:
        sub_group = get_group_from_info(sub_group_info)
        if sub_group.name:
            commands[sub_group.name] = sub_group
        else:
            if sub_group.callback:
                import warnings

                warnings.warn(
                    "The `callback` parameter is not supported when using "
                    "`add_sub()` without a name",
                    stacklevel=5,
                )
            commands.update(sub_group.commands)
            if isinstance(sub_group, cloup.Group):
                for section in sub_group.list_sections(
                    cloup.Context(sub_group), include_default_section=False
                ):
                    sections[section] = section
    solved_info = solve_typer_info_defaults(group_info)
    (
        params,
        convertors,
        context_param_name,
    ) = get_params_convertors_ctx_param_name_from_function(solved_info.callback)
    cls = cast(type[click.Group] | None, solved_info.cls) or TyperGroup
    kwargs: dict[str, Any] = {}
    group_commands = commands
    sections_to_add: list[cloup.Section] = []
    if issubclass(cls, cloup.Group):
        for section in sections.values():
            section_copy = copy(section)
            section_copy.commands = section.commands.copy()
            for name, command in section.commands.items():
                if name in commands and commands[name] is not command:
                    del section_copy.commands[name]
            if section_copy.commands:
                sections_to_add.append(section_copy)
        # Sectioned commands must not also enter Cloup's default section.
        sectioned_names = {
            name for section in sections_to_add for name in section.commands
        }
        group_commands = {
            name: command
            for name, command in commands.items()
            if name not in sectioned_names
        }
        kwargs = {
            "align_sections": solved_info.align_sections,
            "show_subcommand_aliases": solved_info.show_subcommand_aliases,
            "constraints": get_constraints(
                callback=solved_info.callback,
                constraints=solved_info.constraints,
            ),
            "show_constraints": solved_info.show_constraints,
            "align_option_groups": solved_info.align_option_groups,
            "formatter_settings": solved_info.formatter_settings,
        }
    group = cls(
        name=solved_info.name or "",
        commands=group_commands,
        invoke_without_command=solved_info.invoke_without_command,
        no_args_is_help=solved_info.no_args_is_help,
        subcommand_metavar=solved_info.subcommand_metavar,
        chain=solved_info.chain,
        result_callback=solved_info.result_callback,
        context_settings=solved_info.context_settings,
        callback=get_callback(
            callback=solved_info.callback,
            params=params,
            context_param_name=context_param_name,
        ),
        params=params,
        help=solved_info.help,
        epilog=solved_info.epilog,
        short_help=solved_info.short_help,
        options_metavar=solved_info.options_metavar,
        add_help_option=solved_info.add_help_option,
        hidden=solved_info.hidden,
        deprecated=solved_info.deprecated,
        **kwargs,
    )
    if isinstance(group, cloup.Group):
        # Cloup's alias registry is initialized after its constructor adds sections.
        for section in sections_to_add:
            group.add_section(section)
    if solved_info.aliases:
        group.aliases = list(solved_info.aliases)  # type: ignore
    for name, command in commands.items():
        aliases = getattr(command, "aliases", ()) or ()
        for alias in aliases:
            group.alias2name[alias] = name  # type: ignore
    process_help_text(group)
    return group


def get_command_name(name: str) -> str:
    return name.lower().replace("_", "-")


def get_params_convertors_ctx_param_name_from_function(
    callback: Callable[..., Any] | None,
) -> tuple[list[click.Argument | click.Option], dict[str, Any], str | None]:
    params = {}
    convertors = {}
    context_param_name = None
    if callback:
        parameters = get_params_from_function(callback)
        for param_name, param in parameters.items():
            if lenient_issubclass(param.annotation, click.Context):
                context_param_name = param_name
                continue
            click_param, convertor = get_click_param(param)
            if convertor:
                convertors[param_name] = convertor
            params[param_name] = click_param
        callback_obj = cast(Any, callback)
        if hasattr(callback_obj, "__opt_groups"):
            for opt_group, opt_group_params in reversed(callback_obj.__opt_groups):
                for param_name in opt_group_params:
                    option = params.get(param_name, None)
                    if option is None:
                        raise ValueError(f"`{param_name}` is not a parameter")
                    if not isinstance(option, click.Option):
                        raise TypeError(
                            "only parameter of type `Option` can be added to option groups"
                        )
                    option_obj = cast(Any, option)
                    if getattr(option_obj, "group", None) is not None:
                        raise ValueError(
                            f"`{option}` was first assigned to `{option_obj.group}` and then "
                            f"passed as argument to `@option_group({opt_group.title!r}, ...)`"
                        )
                    option_obj.group = opt_group
                    if opt_group.hidden:
                        option.hidden = True
    return list(params.values()), convertors, context_param_name


def get_command_from_info(command_info: CommandInfo) -> click.Command:
    assert command_info.callback, "A command must have a callback function"
    name = command_info.name or get_command_name(
        cast(Any, command_info.callback).__name__
    )
    use_help = command_info.help
    if use_help is None:
        use_help = inspect.getdoc(command_info.callback)
    else:
        use_help = inspect.cleandoc(use_help)
    (
        params,
        convertors,
        context_param_name,
    ) = get_params_convertors_ctx_param_name_from_function(command_info.callback)
    cls = command_info.cls or TyperCommand
    kwargs: dict[str, Any] = {}
    if issubclass(cls, cloup.Command):
        kwargs = {
            "constraints": get_constraints(
                callback=command_info.callback,
                constraints=command_info.constraints,
            ),
            "show_constraints": command_info.show_constraints,
            "align_option_groups": command_info.align_option_groups,
            "formatter_settings": command_info.formatter_settings,
        }
    command = cls(
        name=name,
        context_settings=command_info.context_settings,
        callback=get_callback(
            callback=command_info.callback,
            params=params,
            context_param_name=context_param_name,
        ),
        params=params,
        help=use_help,
        epilog=command_info.epilog,
        short_help=command_info.short_help,
        options_metavar=command_info.options_metavar,
        add_help_option=command_info.add_help_option,
        no_args_is_help=command_info.no_args_is_help,
        hidden=command_info.hidden,
        deprecated=command_info.deprecated,
        **kwargs,
    )
    if command_info.aliases:
        command.aliases = list(command_info.aliases)
    process_help_text(command)
    return command


def determine_type_convertor(type_: Any) -> Callable[[Any], Any] | None:
    convertor: Callable[[Any], Any] | None = None
    if lenient_issubclass(type_, Path):
        convertor = param_path_convertor
    if lenient_issubclass(type_, Enum):
        convertor = generate_enum_convertor(type_)
    return convertor


def param_path_convertor(value: str | Path | None = None) -> Path | None:
    if value is not None:
        return value if isinstance(value, Path) else Path(value)
    return None


def generate_enum_convertor(enum: type[Enum]) -> Callable[[Any], Any]:
    val_map = {str(val.value): val for val in enum}

    def convertor(value: Any) -> Any:
        if isinstance(value, enum):
            return value
        if value is not None:
            val = str(value)
            if val in val_map:
                key = val_map[val]
                return enum(key)

    return convertor


def generate_list_convertor(
    convertor: Callable[[Any], Any] | None,
    default_value: Any,
) -> Callable[[Sequence[Any] | None], list[Any] | None]:
    def internal_convertor(value: Sequence[Any] | None) -> list[Any] | None:
        if value is None or (default_value is None and len(value) == 0):
            return None
        return [convertor(v) if convertor else v for v in value]

    return internal_convertor


def generate_literal_convertor(
    literal_type: click.ParamType[Any],
) -> Callable[[Any], Any]:
    def convertor(value: Any) -> Any:
        return literal_type.convert(value, None, click.get_current_context(silent=True))

    return convertor


def generate_tuple_convertor(
    types: Sequence[Any],
) -> Callable[[tuple[Any, ...] | None], tuple[Any, ...] | None]:
    convertors = [determine_type_convertor(type_) for type_ in types]

    def internal_convertor(
        param_args: tuple[Any, ...] | None,
    ) -> tuple[Any, ...] | None:
        if param_args is None:
            return None
        return tuple(
            convertor(arg) if convertor else arg
            for (convertor, arg) in zip(convertors, param_args, strict=False)
        )

    return internal_convertor


def get_callback(
    *,
    callback: Callable[..., Any] | None = None,
    params: Sequence[click.Parameter] = [],
    context_param_name: str | None = None,
) -> Callable[..., Any] | None:
    if not callback:
        return None
    parameters = get_params_from_function(callback)
    use_params: dict[str, Any] = {}
    for param_name in parameters:
        use_params[param_name] = None
    for param in params:
        if param.name:
            use_params[param.name] = param.default

    def wrapper(**kwargs: Any) -> Any:
        for k, v in kwargs.items():
            use_params[k] = v
        if context_param_name:
            use_params[context_param_name] = click.get_current_context()
        return callback(**use_params)

    update_wrapper(wrapper, callback)
    return wrapper


def get_constraints(
    *,
    callback: Callable[..., Any] | None = None,
    constraints: Sequence["BoundConstraintSpec"] = (),
) -> Sequence["BoundConstraintSpec"]:
    if not callback:
        return constraints
    callback_obj = cast(Any, callback)
    if hasattr(callback_obj, "__cloup_constraints__"):
        decorator_constraints = tuple(reversed(callback_obj.__cloup_constraints__))
        return tuple(constraints) + decorator_constraints

    return constraints


def get_click_type(
    *, annotation: Any, parameter_info: ParameterInfo
) -> click.ParamType[Any]:
    if annotation == Any:
        return click.UNPROCESSED
    if annotation is str:
        return click.STRING
    elif annotation is int:
        if parameter_info.min is not None or parameter_info.max is not None:
            min_ = None
            max_ = None
            if parameter_info.min is not None:
                min_ = int(parameter_info.min)
            if parameter_info.max is not None:
                max_ = int(parameter_info.max)
            return click.IntRange(min=min_, max=max_, clamp=parameter_info.clamp)
        else:
            return click.INT
    elif annotation is float:
        if parameter_info.min is not None or parameter_info.max is not None:
            return click.FloatRange(
                min=parameter_info.min,
                max=parameter_info.max,
                clamp=parameter_info.clamp,
            )
        else:
            return click.FLOAT
    elif annotation is bool:
        return click.BOOL
    elif annotation == UUID:
        return click.UUID
    elif annotation == datetime:
        return click.DateTime(formats=parameter_info.formats)
    elif (
        annotation == Path
        or parameter_info.allow_dash
        or parameter_info.path_type
        or parameter_info.resolve_path
    ):
        return click.Path(
            exists=parameter_info.exists,
            file_okay=parameter_info.file_okay,
            dir_okay=parameter_info.dir_okay,
            writable=parameter_info.writable,
            readable=parameter_info.readable,
            resolve_path=parameter_info.resolve_path,
            allow_dash=parameter_info.allow_dash,
            path_type=parameter_info.path_type,
        )
    elif lenient_issubclass(annotation, FileTextWrite):
        return click.File(
            mode=parameter_info.mode or "w",
            encoding=parameter_info.encoding,
            errors=parameter_info.errors,
            lazy=parameter_info.lazy,
            atomic=parameter_info.atomic,
        )
    elif lenient_issubclass(annotation, FileText):
        return click.File(
            mode=parameter_info.mode or "r",
            encoding=parameter_info.encoding,
            errors=parameter_info.errors,
            lazy=parameter_info.lazy,
            atomic=parameter_info.atomic,
        )
    elif lenient_issubclass(annotation, FileBinaryRead):
        return click.File(
            mode=parameter_info.mode or "rb",
            encoding=parameter_info.encoding,
            errors=parameter_info.errors,
            lazy=parameter_info.lazy,
            atomic=parameter_info.atomic,
        )
    elif lenient_issubclass(annotation, FileBinaryWrite):
        return click.File(
            mode=parameter_info.mode or "wb",
            encoding=parameter_info.encoding,
            errors=parameter_info.errors,
            lazy=parameter_info.lazy,
            atomic=parameter_info.atomic,
        )
    elif lenient_issubclass(annotation, Enum):
        return TyperChoice(
            [item.value for item in annotation],
            case_sensitive=parameter_info.case_sensitive,
        )
    elif get_origin(annotation) is Literal:
        return TyperLiteralChoice(
            get_args(annotation),
            case_sensitive=parameter_info.case_sensitive,
        )
    raise RuntimeError(f"Type not yet supported: {annotation}")  # pragma: no cover


def lenient_issubclass(cls: Any, class_or_tuple: AnyType | tuple[AnyType, ...]) -> bool:
    return isinstance(cls, type) and issubclass(cls, class_or_tuple)


def get_click_param(
    param: ParamMeta,
) -> tuple[click.Argument | click.Option, Any]:
    # First, find out what will be:
    # * ParameterInfo (ArgumentInfo or OptionInfo)
    # * default_value
    # * required
    default_value = None
    required = False
    if isinstance(param.default, ParameterInfo):
        parameter_info = param.default
        if parameter_info.default == Required:
            required = True
        else:
            default_value = parameter_info.default
    elif param.default == Required or param.default is param.empty:
        required = True
        parameter_info = ArgumentInfo()
    else:
        default_value = param.default
        parameter_info = OptionInfo()
    annotation: Any = Any
    if param.annotation is not param.empty:
        annotation = param.annotation
    else:
        annotation = str
    main_type = annotation
    is_list = False
    is_tuple = False
    parameter_type: Any = None
    is_flag = None
    origin = get_origin(main_type)
    # Explicit composite types describe the whole value, including its arity.
    # Ordinary converters retain the container structure from the annotation.
    if isinstance(parameter_info.type, (tuple, ShellQuotedList)) or (
        isinstance(parameter_info.type, click.ParamType)
        and parameter_info.type.is_composite
    ):
        main_type = parameter_info.type
        parameter_type = parameter_info.type
    elif origin is not None:
        # Handle `Optional[SomeType]` and `SomeType | None`.
        if origin is Union or origin is UnionType:
            types = []
            for type_ in get_args(main_type):
                if type_ is NoneType:
                    continue
                types.append(type_)
            if len(types) == 1:
                main_type = types[0]
            else:
                assert parameter_info.type is not None, (
                    "Typer currently doesn't support `Union` types"
                )
            origin = get_origin(main_type)
        # Handle Tuples and Lists
        if lenient_issubclass(origin, list):
            main_type = get_args(main_type)[0]
            assert parameter_info.type is not None or get_origin(main_type) in (
                None,
                Literal,
            ), "List types with complex sub-types are not currently supported"
            if parameter_info.shell_quoted_list and parameter_info.type is None:
                parameter_type = SHELL_QUOTED_LIST
            else:
                is_list = True
        elif lenient_issubclass(origin, tuple):
            types = []
            for type_ in get_args(main_type):
                assert parameter_info.type is not None or get_origin(type_) in (
                    None,
                    Literal,
                ), "Tuple types with complex sub-types are not currently supported"
                types.append(
                    parameter_info.type
                    if parameter_info.type is not None
                    else get_click_type(annotation=type_, parameter_info=parameter_info)
                )
            parameter_type = (
                TyperLiteralTuple(types)
                if any(isinstance(type_, TyperLiteralChoice) for type_ in types)
                else tuple(types)
            )
            is_tuple = True
    if parameter_type is None and parameter_info.type is not None:
        main_type = parameter_info.type
        parameter_type = parameter_info.type
    if parameter_type is None:
        parameter_type = get_click_type(
            annotation=main_type, parameter_info=parameter_info
        )
    convertor = determine_type_convertor(main_type)
    if parameter_type is SHELL_QUOTED_LIST and get_origin(main_type) is Literal:
        literal_type = get_click_type(
            annotation=main_type, parameter_info=parameter_info
        )
        convertor = generate_literal_convertor(literal_type)
    if is_list or parameter_type is SHELL_QUOTED_LIST:
        convertor = generate_list_convertor(
            convertor=convertor, default_value=default_value
        )
    if is_tuple:
        tuple_types = get_args(main_type)
        if parameter_info.type is not None:
            tuple_types = (parameter_info.type,) * len(tuple_types)
        convertor = generate_tuple_convertor(tuple_types)
    if isinstance(parameter_info, OptionInfo):
        if main_type is bool and parameter_info.is_flag is not False:
            is_flag = True
            # Click doesn't accept a flag of type bool, only None, and then it sets it
            # to bool internally
            parameter_type = None
        default_option_name = get_command_name(param.name)
        if is_flag:
            default_option_declaration = (
                f"--{default_option_name}/--no-{default_option_name}"
            )
        else:
            default_option_declaration = f"--{default_option_name}"
        param_decls = [param.name]
        if parameter_info.param_decls:
            param_decls.extend(parameter_info.param_decls)
        else:
            param_decls.append(default_option_declaration)
        return (
            TyperOption(
                # Option
                param_decls=param_decls,
                show_default=parameter_info.show_default,
                prompt=parameter_info.prompt,
                confirmation_prompt=parameter_info.confirmation_prompt,
                prompt_required=parameter_info.prompt_required,
                hide_input=parameter_info.hide_input,
                is_flag=is_flag,
                flag_value=parameter_info.flag_value,
                multiple=is_list,
                count=parameter_info.count,
                allow_from_autoenv=parameter_info.allow_from_autoenv,
                type=parameter_type,
                convertor=convertor,
                help=parameter_info.help,
                hidden=parameter_info.hidden,
                show_choices=parameter_info.show_choices,
                show_envvar=parameter_info.show_envvar,
                # TyperOption
                group=parameter_info.group,
                # Parameter
                required=required,
                default=default_value,
                callback=get_param_callback(
                    callback=parameter_info.callback, convertor=convertor
                ),
                metavar=parameter_info.metavar,
                expose_value=parameter_info.expose_value,
                is_eager=parameter_info.is_eager,
                envvar=parameter_info.envvar,
                shell_complete=get_param_completion(parameter_info.shell_complete),
            ),
            convertor,
        )
    elif isinstance(parameter_info, ArgumentInfo):
        param_decls = [param.name]
        nargs = None
        if is_list:
            nargs = -1
        return (
            TyperArgument(
                # Argument
                param_decls=param_decls,
                type=parameter_type,
                convertor=convertor,
                required=required,
                nargs=nargs,
                # TyperArgument
                show_default=parameter_info.show_default,
                show_choices=parameter_info.show_choices,
                show_envvar=parameter_info.show_envvar,
                allow_from_autoenv=parameter_info.allow_from_autoenv,
                help=parameter_info.help,
                hidden=parameter_info.hidden,
                # Parameter
                default=default_value,
                callback=get_param_callback(
                    callback=parameter_info.callback, convertor=convertor
                ),
                metavar=parameter_info.metavar,
                expose_value=parameter_info.expose_value,
                is_eager=parameter_info.is_eager,
                envvar=parameter_info.envvar,
                shell_complete=get_param_completion(parameter_info.shell_complete),
            ),
            convertor,
        )
    raise AssertionError("A click.Parameter should be returned")  # pragma: no cover


def get_param_callback(
    *,
    callback: Callable[..., Any] | None = None,
    convertor: Callable[..., Any] | None = None,
) -> Callable[..., Any] | None:
    if not callback:
        return None
    parameters = get_params_from_function(callback)
    ctx_name = None
    click_param_name = None
    value_name = None
    untyped_names: list[str] = []
    for param_name, param_sig in parameters.items():
        if lenient_issubclass(param_sig.annotation, click.Context):
            ctx_name = param_name
        elif lenient_issubclass(param_sig.annotation, click.Parameter):
            click_param_name = param_name
        else:
            untyped_names.append(param_name)
    # Extract value param name first
    if untyped_names:
        value_name = untyped_names.pop()
    # If context and Click param were not typed (old/Click callback style), extract them
    if untyped_names:
        if ctx_name is None:
            ctx_name = untyped_names.pop(0)
        if click_param_name is None:
            if untyped_names:
                click_param_name = untyped_names.pop(0)
        if untyped_names:
            raise click.ClickException(
                "Too many CLI parameter callback function parameters"
            )

    def wrapper(ctx: click.Context, param: click.Parameter, value: Any) -> Any:
        use_params: dict[str, Any] = {}
        if ctx_name:
            use_params[ctx_name] = ctx
        if click_param_name:
            use_params[click_param_name] = param
        if value_name:
            if convertor:
                use_value = convertor(value)
            else:
                use_value = value
            use_params[value_name] = use_value
        return callback(**use_params)

    update_wrapper(wrapper, callback)
    return wrapper


def get_param_completion(
    callback: Callable[..., Any] | None = None,
) -> Callable[..., Any] | None:
    if not callback:
        return None
    parameters = get_params_from_function(callback)
    ctx_name = None
    param_name = None
    incomplete_name = None
    unassigned_params = list(parameters.values())
    for param_sig in unassigned_params[:]:
        if lenient_issubclass(param_sig.annotation, click.Context):
            ctx_name = param_sig.name
            unassigned_params.remove(param_sig)
        elif lenient_issubclass(param_sig.annotation, click.Parameter):
            param_name = param_sig.name
            unassigned_params.remove(param_sig)
        elif lenient_issubclass(param_sig.annotation, str):
            incomplete_name = param_sig.name
            unassigned_params.remove(param_sig)
    # If there are still unassigned parameters (not typed), extract by name
    for param_sig in unassigned_params[:]:
        if ctx_name is None and param_sig.name == "ctx":
            ctx_name = param_sig.name
            unassigned_params.remove(param_sig)
        elif param_name is None and param_sig.name == "param":
            param_name = param_sig.name
            unassigned_params.remove(param_sig)
        elif incomplete_name is None and param_sig.name == "incomplete":
            incomplete_name = param_sig.name
            unassigned_params.remove(param_sig)
    # Extract value param name first
    if unassigned_params:
        show_params = " ".join([param.name for param in unassigned_params])
        raise click.ClickException(
            f"Invalid shell-completion callback parameters: {show_params}"
        )

    def wrapper(
        ctx: click.Context, param: click.Parameter, incomplete: str | None
    ) -> Any:
        use_params: dict[str, Any] = {}
        if ctx_name:
            use_params[ctx_name] = ctx
        if param_name:
            use_params[param_name] = param
        if incomplete_name:
            use_params[incomplete_name] = incomplete
        return callback(**use_params)

    update_wrapper(wrapper, callback)
    return wrapper


def run(
    function: Annotated[
        Callable[..., Any],
        Doc(
            """
            The function that should power this CLI application.
            """
        ),
    ],
) -> None:
    """
    This function converts a given function to a CLI application with `Typer()` and
    executes it.

    ## Example

    ```python
    import typer_cloup as typer

    def main(name: str):
        print(f"Hello {name}")

    if __name__ == "__main__":
        typer.run(main)
    ```
    """
    app = Typer()
    app.command()(function)
    app()


def launch(
    url: Annotated[
        str,
        Doc(
            """
            URL or filename of the thing to launch.
            """
        ),
    ],
    wait: Annotated[
        bool,
        Doc(
            """
            Wait for the program to exit before returning. This only works if the
            launched program blocks. In particular, `xdg-open` on Linux does not block.
            """
        ),
    ] = False,
    locate: Annotated[
        bool,
        Doc(
            """
            If this is set to `True`, then instead of launching the application
            associated with the URL, it will attempt to launch a file manager with the
            file located. This might have weird effects if the URL does not point to the
            filesystem.
            """
        ),
    ] = False,
) -> int:
    """
    This function launches the given URL (or filename) in the default
    viewer application for this file type.  If this is an executable, it
    might launch the executable in a new session.  The return value is
    the exit code of the launched application.  Usually, `0` indicates
    success.

    ## Examples
    ```python
    import typer_cloup as typer

    typer.launch("https://typer-cloup.pages.dev/")
    ```

    ```python
    import typer_cloup as typer

    typer.launch("/my/downloaded/file", locate=True)
    ```
    """
    return click.launch(url, wait=wait, locate=locate)
