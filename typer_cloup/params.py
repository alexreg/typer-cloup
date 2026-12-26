import inspect
from gettext import gettext as _
from importlib import metadata
from typing import (
    TYPE_CHECKING,
    Annotated,
    Any,
    Callable,
    List,
    Optional,
    Type,
    Union,
    cast,
)

import click
import cloup
import cloup.constraints
from annotated_doc import Doc

from .models import ArgumentInfo, CommandFunctionType, OptionInfo

if TYPE_CHECKING:  # pragma: no cover
    import click.shell_completion


def Option(
    # Parameter
    default: Annotated[
        Optional[Any],
        Doc(
            """
            Usually, [CLI options](/tutorial/options/index.md) are optional and have a
            default value, passed on like this:

            **Example**

            ```python
            @app.command()
            def main(network: str = typer.Option("CNN")):
                print(f"Training neural network of type: {network}")
            ```

            Note that this usage is deprecated, and we recommend to use `Annotated`
            instead:
            ```python
            @app.command()
            def main(network: Annotated[str, typer.Option()] = "CNN"):
                print(f"Training neural network of type: {network}")
            ```

            You can also use `...`
            ([Ellipsis](https://docs.python.org/3/library/constants.html#Ellipsis)) as
            the "default" value to clarify that this is a required CLI option.
            """
        ),
    ] = ...,
    *param_decls: Annotated[
        str,
        Doc(
            """
            Positional argument that defines how users can call this option on the
            command line. This may be one or multiple aliases, all strings. If not
            defined, Typer will automatically use the function parameter as default
            name. See [the tutorial about CLI Option Names](/tutorial/options/name.md)
            for more details.

            **Example**

            ```python
            @app.command()
            def main(user_name: Annotated[str, typer.Option("--user", "-u", "-x")]):
                print(f"Hello {user_name}")
            ```
            """
        ),
    ],
    type: Annotated[
        Optional[Union[click.types.ParamType[Any], Any]],
        Doc(
            """
            Use your own custom types in Typer applications by providing a parser
            callable with `type` that parses input into your own types:

            **Example**

            ```python
            class CustomClass:
                def __init__(self, value: str):
                    self.value = value

                def __str__(self):
                    return f"<CustomClass: value={self.value}>"

            def my_parser(value: str):
                return CustomClass(value * 2)

            @app.command()
            def main(opt: Annotated[CustomClass, typer.Option(type=my_parser)] = "Foo"):
                print(f"--opt is {opt}")
            ```

            Define this parameter to use a
            [custom Click type](https://click.palletsprojects.com/en/stable/parameters/#implementing-custom-types)
            in your Typer applications.

            **Example**

            ```python
            import click

            class MyClass:
                def __init__(self, value: str):
                    self.value = value

                def __str__(self):
                    return f"<MyClass: value={self.value}>"

            class MyParser(click.ParamType):
                name = "MyClass"

                def convert(self, value, param, ctx):
                    return MyClass(value * 3)

            @app.command()
            def main(opt: Annotated[MyClass, typer.Option(type=MyParser())] = "Foo"):
                print(f"--opt is {opt}")
            ```

            The explicit `type` overrides conversion of each value while list and tuple
            annotations retain their container structure. Composite Click types and
            `ShellQuotedList` override the entire parameter. For other converters that
            produce a whole container, annotate the parameter with `Any`.
            """
        ),
    ] = None,
    callback: Annotated[
        Optional[Callable[..., Any]],
        Doc(
            """
            Add a callback to this CLI Option, to execute additional logic after its
            value was received from the terminal. See
            [the tutorial about callbacks](/tutorial/options/callback-and-context.md)
            for more details.

            **Example**

            ```python
            def name_callback(value: str):
                if value != "Deadpool":
                    raise typer.BadParameter("Only Deadpool is allowed")
                return value

            @app.command()
            def main(name: Annotated[str, typer.Option(callback=name_callback)]):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = None,
    metavar: Annotated[
        Optional[str],
        Doc(
            """
            Customize the name displayed in the [help text](/tutorial/options/help.md)
            to represent this CLI option. Note that this doesn't influence the way the
            option must be called.

            **Example**

            ```python
            @app.command()
            def main(user: Annotated[str, typer.Option(metavar="User name")]):
                print(f"Hello {user}")
            ```
            """
        ),
    ] = None,
    expose_value: Annotated[
        bool,
        Doc(
            """
            **Note**: you probably shouldn't use this parameter, it is inherited from
            Click and supported for compatibility.

            ---

            If this is `True` then the value is passed onwards to the command callback
            and stored on the context, otherwise it’s skipped.
            """
        ),
    ] = True,
    is_eager: Annotated[
        bool,
        Doc(
            """
            Mark a CLI Option to be "eager", ensuring it gets processed before other CLI
            parameters. This could be relevant when there are other parameters with
            callbacks that could exit the program early. For more information and an
            extended example, see the documentation
            [here](/tutorial/options/version.md#fix-with-is_eager).
            """
        ),
    ] = False,
    envvar: Annotated[
        Optional[Union[str, List[str]]],
        Doc(
            """
            Configure a CLI Option to read its value from an environment variable if it
            is not provided in the command line. For more information, see the
            [documentation on Environment Variables](/tutorial/arguments/envvar.md).

            **Example**

            ```python
            @app.command()
            def main(user: Annotated[str, typer.Option(envvar="ME")]):
                print(f"Hello {user}")
            ```
            """
        ),
    ] = None,
    shell_complete: Annotated[
        Optional[
            Callable[
                [click.Context, click.Parameter, str],
                Union[List["click.shell_completion.CompletionItem"], List[str]],
            ]
        ],
        Doc(
            """
            Completion callback accepting any of `ctx`, `param`, and `incomplete`.
            Return strings or Click `CompletionItem` objects.
            """
        ),
    ] = None,
    default_factory: Annotated[
        Optional[Callable[[], Any]],
        Doc(
            """
            Provide a custom function that dynamically generates a
            [default](/tutorial/arguments/default.md) for this CLI Option.

            **Example**

            ```python
            import random

            def get_name():
                return random.choice(["Me", "Myself", "I"])

            @app.command()
            def main(name: Annotated[str, typer.Option(default_factory=get_name)]):
                print(f"Hello {name}")
            ```

            Cannot be combined with an ordinary default value.
            """
        ),
    ] = None,
    # Option
    show_default: Annotated[
        Union[bool, str, Callable[[], Union[bool, str]]],
        Doc(
            """
            When set to `False`, don't show the default value of this CLI Option in the
            [help text](/tutorial/options/help.md).

            **Example**

            ```python
            @app.command()
            def main(name: Annotated[str, typer.Option(show_default=False)] = "Rick"):
                print(f"Hello {name}")
            ```

            You can also provide a custom label or a callable returning either setting.
            """
        ),
    ] = True,
    prompt: Annotated[
        Union[bool, str],
        Doc(
            """
            When set to `True`, a prompt will appear to ask for the value of this CLI
            Option if it was not provided:

            **Example**

            ```python
            @app.command()
            def main(name: str, lastname: Annotated[str, typer.Option(prompt=True)]):
                print(f"Hello {name} {lastname}")
            ```
            """
        ),
    ] = False,
    confirmation_prompt: Annotated[
        bool,
        Doc(
            """
            When set to `True`, a user will need to type a prompted value twice (may be
            useful for passwords etc.).

            **Example**

            ```python
            @app.command()
            def main(
                project: Annotated[
                    str, typer.Option(prompt=True, confirmation_prompt=True)
                ],
            ):
                print(f"Deleting project {project}")
            ```
            """
        ),
    ] = False,
    prompt_required: Annotated[
        bool,
        Doc(
            """
            **Note**: you probably shouldn't use this parameter, it is inherited from
            Click and supported for compatibility.

            ---

            If this is `False` then a prompt is only shown if the option's flag is given
            without a value.
            """
        ),
    ] = True,
    hide_input: Annotated[
        bool,
        Doc(
            """
            When you've configured a prompt, for instance for
            [querying a password](/tutorial/options/password.md), don't show anything on
            the screen while the user is typing the value.

            **Example**

            ```python
            @app.command()
            def login(
                name: str,
                password: Annotated[str, typer.Option(prompt=True, hide_input=True)],
            ):
                print(f"Hello {name}. Doing something very secure with password.")
            ```
            """
        ),
    ] = False,
    is_flag: Annotated[
        Optional[bool],
        Doc(
            """
            Set to `False` to accept a value for a `bool` annotation instead of
            generating a flag.
            """
        ),
    ] = None,
    flag_value: Annotated[
        Optional[Any],
        Doc(
            """
            Value associated with activating a flag. An omitted value lets Click choose
            its default.
            """
        ),
    ] = None,
    count: Annotated[
        bool,
        Doc(
            """
            Make a CLI Option work as a
            [counter](/tutorial/parameter-types/number.md#counter-cli-options). The CLI
            option will have the `int` value representing the number of times the option
            was used on the command line.

            **Example**

            ```python
            @app.command()
            def main(
                verbose: Annotated[
                    int, typer.Option("--verbose", "-v", count=True)
                ] = 0,
            ):
                print(f"Verbose level is {verbose}")
            ```
            """
        ),
    ] = False,
    allow_from_autoenv: Annotated[
        bool,
        Doc(
            """
            **Note**: you probably shouldn't use this parameter, it is inherited from
            Click and supported for compatibility.

            ---

            If this is enabled then the value of this parameter will be pulled from an
            environment variable in case a prefix is defined on the context.
            """
        ),
    ] = True,
    help: Annotated[
        Optional[str],
        Doc(
            """
            Help text for this CLI Option. See
            [the tutorial about CLI Options with help](/tutorial/options/help.md) for
            more details.

            **Example**

            ```python
            @app.command()
            def greet(
                name: Annotated[str, typer.Option(help="Person to greet")] = "Deadpool",
            ):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = None,
    hidden: Annotated[
        bool,
        Doc(
            """
            Hide this CLI Option from [help outputs](/tutorial/options/help.md). `False`
            by default.

            **Example**

            ```python
            @app.command()
            def greet(name: Annotated[str, typer.Option(hidden=True)] = "Deadpool"):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = False,
    show_choices: Annotated[
        bool,
        Doc(
            """
            Display allowed choices in the option's help and prompts.
            """
        ),
    ] = True,
    show_envvar: Annotated[
        bool,
        Doc(
            """
            When an ["envvar"](/tutorial/arguments/envvar.md) is defined, prevent it
            from showing up in the help text:

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Option(envvar="ME", show_envvar=False)],
            ):
                print(f"Hello {user}")
            ```
            """
        ),
    ] = True,
    group: Annotated[
        Optional[cloup.OptionGroup],
        Doc(
            """
            Cloup `OptionGroup` containing this option, including its help and
            constraint settings.
            """
        ),
    ] = None,
    # Choice
    case_sensitive: Annotated[
        bool,
        Doc(
            """
            For a CLI Option representing an
            [Enum (choice)](/tutorial/parameter-types/enum.md), you can allow
            case-insensitive matching with this parameter:

            **Example**

            ```python
            from enum import Enum

            class NeuralNetwork(str, Enum):
                simple = "simple"
                conv = "conv"
                lstm = "lstm"

            @app.command()
            def main(
                network: Annotated[NeuralNetwork, typer.Option(case_sensitive=False)]):
                print(f"Training neural network of type: {network.value}")
            ```

            With this setting, `"LSTM"` or `"lstm"` will both be valid values that will
            be resolved to `NeuralNetwork.lstm`.

            This setting also applies to `Literal` choices.
            """
        ),
    ] = True,
    # Numbers
    min: Annotated[
        Optional[Union[int, float]],
        Doc(
            """
            For a CLI Option representing a
            [number](/tutorial/parameter-types/number.md) (`int` or `float`), you can
            define numeric validations with `min` and `max` values:

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Argument()],
                user_id: Annotated[int, typer.Option(min=1, max=1000)],
            ):
                print(f"ID for {user} is {user_id}")
            ```

            If the user attempts to input an invalid number, an error will be shown,
            explaining why the value is invalid.
            """
        ),
    ] = None,
    max: Annotated[
        Optional[Union[int, float]],
        Doc(
            """
            For a CLI Option representing a
            [number](/tutorial/parameter-types/number.md) (`int` or `float`), you can
            define numeric validations with `min` and `max` values:

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Argument()],
                user_id: Annotated[int, typer.Option(min=1, max=1000)],
            ):
                print(f"ID for {user} is {user_id}")
            ```

            If the user attempts to input an invalid number, an error will be shown,
            explaining why the value is invalid.
            """
        ),
    ] = None,
    clamp: Annotated[
        bool,
        Doc(
            """
            For a CLI Option representing a
            [number](/tutorial/parameter-types/number.md) and that is bounded by using
            `min` and/or `max`, you can opt to use the closest minimum or maximum value
            instead of raising an error when the value is out of bounds. This is done by
            setting `clamp` to `True`.

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Argument()],
                user_id: Annotated[int, typer.Option(min=1, max=1000, clamp=True)],
            ):
                print(f"ID for {user} is {user_id}")
            ```

            If the user attempts to input `3420` for `user_id`, this will internally be
            converted to `1000`.
            """
        ),
    ] = False,
    # DateTime
    formats: Annotated[
        Optional[List[str]],
        Doc(
            """
            For a CLI Option representing a
            [DateTime object](/tutorial/parameter-types/datetime.md), you can customize
            the formats that can be parsed automatically:

            **Example**

            ```python
            from datetime import datetime

            @app.command()
            def main(
                birthday: Annotated[
                    datetime,
                    typer.Option(
                        formats=["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y"]
                    ),
                ],
            ):
                print(f"Birthday defined at: {birthday}")
            ```
            """
        ),
    ] = None,
    # File
    mode: Annotated[
        Optional[str],
        Doc(
            """
            For a CLI Option representing a
            [File object](/tutorial/parameter-types/file.md), you can customize the mode
            to open the file with. If unset, Typer will set a
            [sensible value by default](/tutorial/parameter-types/file.md#advanced-mode).

            **Example**

            ```python
            @app.command()
            def main(config: Annotated[typer.FileText, typer.Option(mode="a")]):
                config.write("This is a single line\\n")
                print("Config line written")
            ```
            """
        ),
    ] = None,
    encoding: Annotated[
        Optional[str],
        Doc(
            """
            Customize the encoding of this CLI Option represented by a
            [File object](/tutorial/parameter-types/file.md).

            **Example**

            ```python
            @app.command()
            def main(
                config: Annotated[typer.FileTextWrite, typer.Option(encoding="utf-8")],
            ):
                config.write("All the text gets written\\n")
            ```
            """
        ),
    ] = None,
    errors: Annotated[
        Optional[str],
        Doc(
            """
            **Note**: you probably shouldn't use this parameter, it is inherited from
            Click and supported for compatibility.

            ---

            The error handling mode.
            """
        ),
    ] = "strict",
    lazy: Annotated[
        Optional[bool],
        Doc(
            """
            For a CLI Option representing a
            [File object](/tutorial/parameter-types/file.md), by default the file will
            not be created until you actually start writing to it. You can change this
            behaviour by setting this parameter. By default, it's set to `True` for
            writing and to `False` for reading.

            **Example**

            ```python
            @app.command()
            def main(
                config: Annotated[typer.FileText, typer.Option(mode="a", lazy=False)],
            ):
                config.write("This is a single line\\n")
                print("Config line written")
            ```
            """
        ),
    ] = None,
    atomic: Annotated[
        bool,
        Doc(
            """
            For a CLI Option representing a
            [File object](/tutorial/parameter-types/file.md), you can ensure that all
            write instructions first go into a temporal file, and are only moved to the
            final destination after completing by setting `atomic` to `True`. This can
            be useful for files with potential concurrent access.

            **Example**

            ```python
            @app.command()
            def main(config: Annotated[typer.FileTextWrite, typer.Option(atomic=True)]):
                config.write("All the text")
            ```
            """
        ),
    ] = False,
    # Path
    exists: Annotated[
        bool,
        Doc(
            """
            When set to `True` for a
            [`Path` CLI Option](/tutorial/parameter-types/path.md), additional
            validation is performed to check that the file or directory exists. If not,
            the value will be invalid.

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Option(exists=True)]):
                text = config.read_text()
                print(f"Config file contents: {text}")
            ```
            """
        ),
    ] = False,
    file_okay: Annotated[
        bool,
        Doc(
            """
            Determine whether or not a
            [`Path` CLI Option](/tutorial/parameter-types/path.md) is allowed to refer
            to a file. When this is set to `False`, the application will raise a
            validation error when a path to a file is given.

            **Example**

            ```python
            from pathlib import Path


            @app.command()
            def main(
                config: Annotated[Path, typer.Option(exists=True, file_okay=False)],
            ):
                print(f"Directory listing: {[x.name for x in config.iterdir()]}")
            ```
            """
        ),
    ] = True,
    dir_okay: Annotated[
        bool,
        Doc(
            """
            Determine whether or not a
            [`Path` CLI Option](/tutorial/parameter-types/path.md) is allowed to refer
            to a directory. When this is set to `False`, the application will raise a
            validation error when a path to a directory is given.

            **Example**

            ```python
            from pathlib import Path


            @app.command()
            def main(
                config: Annotated[Path, typer.Argument(exists=True, dir_okay=False)],
            ):
                text = config.read_text()
                print(f"Config file contents: {text}")
            ```
            """
        ),
    ] = True,
    writable: Annotated[
        bool,
        Doc(
            """
            Whether or not to perform a writable check for this
            [`Path` CLI Option](/tutorial/parameter-types/path.md).

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Option(writable=True)]):
                config.write_text("All the text")
            ```
            """
        ),
    ] = False,
    readable: Annotated[
        bool,
        Doc(
            """
            Whether or not to perform a readable check for this
            [`Path` CLI Option](/tutorial/parameter-types/path.md).

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Option(readable=True)]):
                config.read_text()
            ```
            """
        ),
    ] = True,
    resolve_path: Annotated[
        bool,
        Doc(
            """
            Whether or not to fully resolve the path of this
            [`Path` CLI Option](/tutorial/parameter-types/path.md), meaning that the
            path becomes absolute and symlinks are resolved.

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Option(resolve_path=True)]):
                config.read_text()
            ```
            """
        ),
    ] = False,
    allow_dash: Annotated[
        bool,
        Doc(
            """
            When set to `True`, a single dash for this
            [`Path` CLI Option](/tutorial/parameter-types/path.md) would be a valid
            value, indicating standard streams. This is a more advanced use-case.
            """
        ),
    ] = False,
    path_type: Annotated[
        Union[None, Type[str], Type[bytes]],
        Doc(
            """
            Click path representation, such as `str` or `bytes`. A `Path` annotation
            also applies Typer-Cloup's path conversion.
            """
        ),
    ] = None,
    # Shell-Quoted List
    shell_quoted_list: Annotated[
        bool,
        Doc(
            """
            Split a single value using shell quoting for a list annotation. Explicit
            `type` conversion takes precedence.
            """
        ),
    ] = False,
) -> Any:
    """
    A [CLI Option](/tutorial/options/index.md) is a parameter to your command line
    application that is called with a single or double dash, something like `--verbose`
    or `-v`.

    Often, CLI Options are optional, meaning that users can omit them from the command.
    However, you can set them to be required by using `Annotated` and omitting a default
    value.

    ## Example

    ```python
    @app.command()
    def register(
        user: Annotated[str, typer.Argument()],
        age: Annotated[int, typer.Option(min=18)],
    ):
        print(f"User is {user}")
        print(f"--age is {age}")
    ```

    Note how in this example, `--age` is a required CLI Option.
    """

    return OptionInfo(
        # Parameter
        default=default,
        default_factory=default_factory,
        param_decls=param_decls,
        type=type,
        callback=callback,
        metavar=metavar,
        expose_value=expose_value,
        is_eager=is_eager,
        envvar=envvar,
        shell_complete=shell_complete,
        # Option
        show_default=show_default,
        prompt=prompt,
        confirmation_prompt=confirmation_prompt,
        prompt_required=prompt_required,
        hide_input=hide_input,
        is_flag=is_flag,
        flag_value=flag_value,
        count=count,
        allow_from_autoenv=allow_from_autoenv,
        help=help,
        hidden=hidden,
        show_choices=show_choices,
        show_envvar=show_envvar,
        group=group,
        # Choice
        case_sensitive=case_sensitive,
        # Numbers
        min=min,
        max=max,
        clamp=clamp,
        # DateTime
        formats=formats,
        # File
        mode=mode,
        encoding=encoding,
        errors=errors,
        lazy=lazy,
        atomic=atomic,
        # Path
        exists=exists,
        file_okay=file_okay,
        dir_okay=dir_okay,
        writable=writable,
        readable=readable,
        resolve_path=resolve_path,
        allow_dash=allow_dash,
        path_type=path_type,
        # Shell-Quoted List
        shell_quoted_list=shell_quoted_list,
    )


def Argument(
    # Parameter
    default: Annotated[
        Optional[Any],
        Doc(
            """
            By default, CLI arguments are required. However, by giving them a default
            value they become [optional](/tutorial/arguments/optional.md):

            **Example**

            ```python
            @app.command()
            def main(name: str = typer.Argument("World")):
                print(f"Hello {name}!")
            ```

            Note that this usage is deprecated, and we recommend to use `Annotated`
            instead:
            ```python
            @app.command()
            def main(name: Annotated[str, typer.Argument()] = "World"):
                print(f"Hello {name}!")
            ```
            """
        ),
    ] = ...,
    *,
    type: Annotated[
        Optional[Union[click.types.ParamType[Any], Any]],
        Doc(
            """
            Use your own custom types in Typer applications by providing a parser
            callable with `type` that parses input into your own types:

            **Example**

            ```python
            class CustomClass:
                def __init__(self, value: str):
                    self.value = value

                def __str__(self):
                    return f"<CustomClass: value={self.value}>"

            def my_parser(value: str):
                return CustomClass(value * 2)

            @app.command()
            def main(arg: Annotated[CustomClass, typer.Argument(type=my_parser)]):
                print(f"arg is {arg}")
            ```

            Define this parameter to use a
            [custom Click type](https://click.palletsprojects.com/en/stable/parameters/#implementing-custom-types)
            in your Typer applications.

            **Example**

            ```python
            import click

            class MyClass:
                def __init__(self, value: str):
                    self.value = value

                def __str__(self):
                    return f"<MyClass: value={self.value}>"

            class MyParser(click.ParamType):
                name = "MyClass"

                def convert(self, value, param, ctx):
                    return MyClass(value * 3)

            @app.command()
            def main(arg: Annotated[MyClass, typer.Argument(type=MyParser())]):
                print(f"arg is {arg}")
            ```

            The explicit `type` overrides conversion of each value while list and tuple
            annotations retain their container structure. Composite Click types and
            `ShellQuotedList` override the entire parameter. For other converters that
            produce a whole container, annotate the parameter with `Any`.
            """
        ),
    ] = None,
    callback: Annotated[
        Optional[Callable[..., Any]],
        Doc(
            """
            Add a callback to this CLI Argument, to execute additional logic with the
            value received from the terminal. See
            [the tutorial about callbacks](/tutorial/options/callback-and-context.md)
            for more details.

            **Example**

            ```python
            def name_callback(value: str):
                if value != "Deadpool":
                    raise typer.BadParameter("Only Deadpool is allowed")
                return value

            @app.command()
            def main(name: Annotated[str, typer.Argument(callback=name_callback)]):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = None,
    metavar: Annotated[
        Optional[str],
        Doc(
            """
            Customize the name displayed in the help text to represent this CLI
            Argument. By default, it will be the same name you declared, in uppercase.
            See
            [the tutorial about CLI Arguments with Help](/tutorial/arguments/help.md#custom-help-name-metavar)
            for more details.

            **Example**

            ```python
            @app.command()
            def main(name: Annotated[str, typer.Argument(metavar="✨username✨")]):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = None,
    expose_value: Annotated[
        bool,
        Doc(
            """
            **Note**: you probably shouldn't use this parameter, it is inherited from
            Click and supported for compatibility.

            ---

            If this is `True` then the value is passed onwards to the command callback
            and stored on the context, otherwise it’s skipped.
            """
        ),
    ] = True,
    is_eager: Annotated[
        bool,
        Doc(
            """
            Set an argument to "eager" to ensure it gets processed before other CLI
            parameters. This could be relevant when there are other parameters with
            callbacks that could exit the program early. For more information and an
            extended example, see the documentation
            [here](/tutorial/options/version.md#fix-with-is_eager).
            """
        ),
    ] = False,
    envvar: Annotated[
        Optional[Union[str, List[str]]],
        Doc(
            """
            Configure an argument to read a value from an environment variable if it is
            not provided in the command line as a CLI argument. For more information,
            see the
            [documentation on Environment Variables](/tutorial/arguments/envvar.md).

            **Example**

            ```python
            @app.command()
            def main(name: Annotated[str, typer.Argument(envvar="ME")]):
                print(f"Hello Mr. {name}")
            ```
            """
        ),
    ] = None,
    shell_complete: Annotated[
        Optional[
            Callable[
                [click.Context, click.Parameter, str],
                Union[List["click.shell_completion.CompletionItem"], List[str]],
            ]
        ],
        Doc(
            """
            Completion callback accepting any of `ctx`, `param`, and `incomplete`.
            Return strings or Click `CompletionItem` objects.
            """
        ),
    ] = None,
    default_factory: Annotated[
        Optional[Callable[[], Any]],
        Doc(
            """
            Provide a custom function that dynamically generates a
            [default](/tutorial/arguments/default.md) for this CLI Argument.

            **Example**

            ```python
            import random

            def get_name():
                return random.choice(["Me", "Myself", "I"])

            @app.command()
            def main(name: Annotated[str, typer.Argument(default_factory=get_name)]):
                print(f"Hello {name}")
            ```

            Cannot be combined with an ordinary default value.
            """
        ),
    ] = None,
    # TyperArgument
    show_default: Annotated[
        Union[bool, str, Callable[[], Union[bool, str]]],
        Doc(
            """
            When set to `False`, don't show the default value of this CLI Argument in
            the [help text](/tutorial/arguments/help.md).

            **Example**

            ```python
            @app.command()
            def main(name: Annotated[str, typer.Argument(show_default=False)] = "Rick"):
                print(f"Hello {name}")
            ```

            You can also provide a custom label or a callable returning either setting.
            """
        ),
    ] = True,
    show_choices: Annotated[
        bool,
        Doc(
            """
            Retained for compatibility. This currently has no effect on argument
            choice display.
            """
        ),
    ] = True,
    show_envvar: Annotated[
        bool,
        Doc(
            """
            When an ["envvar"](/tutorial/arguments/envvar.md) is defined, prevent it
            from showing up in the help text:

            **Example**

            ```python
            @app.command()
            def main(
                name: Annotated[str, typer.Argument(envvar="ME", show_envvar=False)],
            ):
                print(f"Hello Mr. {name}")
            ```
            """
        ),
    ] = True,
    allow_from_autoenv: Annotated[
        bool,
        Doc(
            """
            Allow environment variables inferred from the context's
            `auto_envvar_prefix`.
            """
        ),
    ] = False,
    help: Annotated[
        Optional[str],
        Doc(
            """
            Help text for this CLI Argument. See
            [the tutorial about CLI Arguments with help](/tutorial/arguments/help.md)
            for more details.

            **Example**

            ```python
            @app.command()
            def greet(name: Annotated[str, typer.Argument(help="Person to greet")]):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = None,
    hidden: Annotated[
        bool,
        Doc(
            """
            Hide this CLI Argument from [help outputs](/tutorial/arguments/help.md).
            `False` by default.

            **Example**

            ```python
            @app.command()
            def main(name: Annotated[str, typer.Argument(hidden=True)] = "World"):
                print(f"Hello {name}")
            ```
            """
        ),
    ] = False,
    # Choice
    case_sensitive: Annotated[
        bool,
        Doc(
            """
            For a CLI Argument representing an
            [Enum (choice)](/tutorial/parameter-types/enum.md), you can allow
            case-insensitive matching with this parameter:

            **Example**

            ```python
            from enum import Enum


            class NeuralNetwork(str, Enum):
                simple = "simple"
                conv = "conv"
                lstm = "lstm"


            @app.command()
            def main(
                network: Annotated[NeuralNetwork, typer.Argument(case_sensitive=False)],
            ):
                print(f"Training neural network of type: {network.value}")
            ```

            With this setting, `"LSTM"` or `"lstm"` will both be valid values that will
            be resolved to `NeuralNetwork.lstm`.

            This setting also applies to `Literal` choices.
            """
        ),
    ] = True,
    # Numbers
    min: Annotated[
        Optional[Union[int, float]],
        Doc(
            """
            For a CLI Argument representing a
            [number](/tutorial/parameter-types/number.md) (`int` or `float`), you can
            define numeric validations with `min` and `max` values:

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Argument()],
                user_id: Annotated[int, typer.Argument(min=1, max=1000)],
            ):
                print(f"ID for {user} is {user_id}")
            ```

            If the user attempts to input an invalid number, an error will be shown,
            explaining why the value is invalid.
            """
        ),
    ] = None,
    max: Annotated[
        Optional[Union[int, float]],
        Doc(
            """
            For a CLI Argument representing a
            [number](/tutorial/parameter-types/number.md) (`int` or `float`), you can
            define numeric validations with `min` and `max` values:

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Argument()],
                user_id: Annotated[int, typer.Argument(min=1, max=1000)],
            ):
                print(f"ID for {user} is {user_id}")
            ```

            If the user attempts to input an invalid number, an error will be shown,
            explaining why the value is invalid.
            """
        ),
    ] = None,
    clamp: Annotated[
        bool,
        Doc(
            """
            For a CLI Argument representing a
            [number](/tutorial/parameter-types/number.md) and that is bounded by using
            `min` and/or `max`, you can opt to use the closest minimum or maximum value
            instead of raising an error. This is done by setting `clamp` to `True`.

            **Example**

            ```python
            @app.command()
            def main(
                user: Annotated[str, typer.Argument()],
                user_id: Annotated[int, typer.Argument(min=1, max=1000, clamp=True)],
            ):
                print(f"ID for {user} is {user_id}")
            ```

            If the user attempts to input `3420` for `user_id`, this will internally be
            converted to `1000`.
            """
        ),
    ] = False,
    # DateTime
    formats: Annotated[
        Optional[List[str]],
        Doc(
            """
            For a CLI Argument representing a
            [DateTime object](/tutorial/parameter-types/datetime.md), you can customize
            the formats that can be parsed automatically:

            **Example**

            ```python
            from datetime import datetime

            @app.command()
            def main(
                birthday: Annotated[
                    datetime,
                    typer.Argument(
                        formats=["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y"]
                    ),
                ],
            ):
                print(f"Birthday defined at: {birthday}")
            ```
            """
        ),
    ] = None,
    # File
    mode: Annotated[
        Optional[str],
        Doc(
            """
            For a CLI Argument representing a
            [File object](/tutorial/parameter-types/file.md), you can customize the mode
            to open the file with. If unset, Typer will set a
            [sensible value by default](/tutorial/parameter-types/file.md#advanced-mode).

            **Example**

            ```python
            @app.command()
            def main(config: Annotated[typer.FileText, typer.Argument(mode="a")]):
                config.write("This is a single line\\n")
                print("Config line written")
            ```
            """
        ),
    ] = None,
    encoding: Annotated[
        Optional[str],
        Doc(
            """
            Customize the encoding of this CLI Argument represented by a
            [File object](/tutorial/parameter-types/file.md).

            **Example**

            ```python
            @app.command()
            def main(
                config: Annotated[
                    typer.FileTextWrite, typer.Argument(encoding="utf-8")
                ],
            ):
                config.write("All the text gets written\\n")
            ```
            """
        ),
    ] = None,
    errors: Annotated[
        Optional[str],
        Doc(
            """
            **Note**: you probably shouldn't use this parameter, it is inherited from
            Click and supported for compatibility.

            ---

            The error handling mode.
            """
        ),
    ] = "strict",
    lazy: Annotated[
        Optional[bool],
        Doc(
            """
            For a CLI Argument representing a
            [File object](/tutorial/parameter-types/file.md), by default the file will
            not be created until you actually start writing to it. You can change this
            behaviour by setting this parameter. By default, it's set to `True` for
            writing and to `False` for reading.

            **Example**

            ```python
            @app.command()
            def main(
                config: Annotated[typer.FileText, typer.Argument(mode="a", lazy=False)],
            ):
                config.write("This is a single line\\n")
                print("Config line written")
            ```
            """
        ),
    ] = None,
    atomic: Annotated[
        bool,
        Doc(
            """
            For a CLI Argument representing a
            [File object](/tutorial/parameter-types/file.md), you can ensure that all
            write instructions first go into a temporal file, and are only moved to the
            final destination after completing by setting `atomic` to `True`. This can
            be useful for files with potential concurrent access.

            **Example**

            ```python
            @app.command()
            def main(
                config: Annotated[typer.FileTextWrite, typer.Argument(atomic=True)],
            ):
                config.write("All the text")
            ```
            """
        ),
    ] = False,
    # Path
    exists: Annotated[
        bool,
        Doc(
            """
            When set to `True` for a
            [`Path` argument](/tutorial/parameter-types/path.md), additional validation
            is performed to check that the file or directory exists. If not, the value
            will be invalid.

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Argument(exists=True)]):
                text = config.read_text()
                print(f"Config file contents: {text}")
            ```
            """
        ),
    ] = False,
    file_okay: Annotated[
        bool,
        Doc(
            """
            Determine whether or not a
            [`Path` argument](/tutorial/parameter-types/path.md) is allowed to refer to
            a file. When this is set to `False`, the application will raise a validation
            error when a path to a file is given.

            **Example**

            ```python
            from pathlib import Path


            @app.command()
            def main(
                config: Annotated[Path, typer.Argument(exists=True, file_okay=False)],
            ):
                print(f"Directory listing: {[x.name for x in config.iterdir()]}")
            ```
            """
        ),
    ] = True,
    dir_okay: Annotated[
        bool,
        Doc(
            """
            Determine whether or not a
            [`Path` argument](/tutorial/parameter-types/path.md) is allowed to refer to
            a directory. When this is set to `False`, the application will raise a
            validation error when a path to a directory is given.

            **Example**

            ```python
            from pathlib import Path


            @app.command()
            def main(
                config: Annotated[Path, typer.Argument(exists=True, dir_okay=False)],
            ):
                text = config.read_text()
                print(f"Config file contents: {text}")
            ```
            """
        ),
    ] = True,
    writable: Annotated[
        bool,
        Doc(
            """
            Whether or not to perform a writable check for this
            [`Path` argument](/tutorial/parameter-types/path.md).

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Argument(writable=True)]):
                config.write_text("All the text")
            ```
            """
        ),
    ] = False,
    readable: Annotated[
        bool,
        Doc(
            """
            Whether or not to perform a readable check for this
            [`Path` argument](/tutorial/parameter-types/path.md).

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Argument(readable=True)]):
                config.read_text()
            ```
            """
        ),
    ] = True,
    resolve_path: Annotated[
        bool,
        Doc(
            """
            Whether or not to fully resolve the path of this
            [`Path` argument](/tutorial/parameter-types/path.md), meaning that the path
            becomes absolute and symlinks are resolved.

            **Example**

            ```python
            from pathlib import Path

            @app.command()
            def main(config: Annotated[Path, typer.Argument(resolve_path=True)]):
                config.read_text()
            ```
            """
        ),
    ] = False,
    allow_dash: Annotated[
        bool,
        Doc(
            """
            When set to `True`, a single dash for this
            [`Path` argument](/tutorial/parameter-types/path.md) would be a valid value,
            indicating standard streams. This is a more advanced use-case.
            """
        ),
    ] = False,
    path_type: Annotated[
        Union[None, Type[str], Type[bytes]],
        Doc(
            """
            Click path representation, such as `str` or `bytes`. A `Path` annotation
            also applies Typer-Cloup's path conversion.
            """
        ),
    ] = None,
    # Shell-Quoted List
    shell_quoted_list: Annotated[
        bool,
        Doc(
            """
            Split a single value using shell quoting for a list annotation. Explicit
            `type` conversion takes precedence.
            """
        ),
    ] = False,
) -> Any:
    """
    A [CLI Argument](/tutorial/arguments/index.md) is a positional parameter to your
    command line application.

    Often, CLI Arguments are required, meaning that users have to specify them. However,
    you can set them to be optional by defining a default value:

    ## Example

    ```python
    @app.command()
    def main(name: Annotated[str, typer.Argument()] = "World"):
        print(f"Hello {name}!")
    ```

    Note how in this example, if `name` is not specified on the command line, the
    application will still execute normally and print "Hello World!".
    """

    return ArgumentInfo(
        # Parameter
        default=default,
        default_factory=default_factory,
        # Arguments can only have one param declaration
        # it will be generated from the param name
        param_decls=None,
        type=type,
        callback=callback,
        metavar=metavar,
        expose_value=expose_value,
        is_eager=is_eager,
        envvar=envvar,
        shell_complete=shell_complete,
        # TyperArgument
        show_default=show_default,
        show_choices=show_choices,
        show_envvar=show_envvar,
        allow_from_autoenv=allow_from_autoenv,
        help=help,
        hidden=hidden,
        # Choice
        case_sensitive=case_sensitive,
        # Numbers
        min=min,
        max=max,
        clamp=clamp,
        # DateTime
        formats=formats,
        # File
        mode=mode,
        encoding=encoding,
        errors=errors,
        lazy=lazy,
        atomic=atomic,
        # Path
        exists=exists,
        file_okay=file_okay,
        dir_okay=dir_okay,
        writable=writable,
        readable=readable,
        resolve_path=resolve_path,
        allow_dash=allow_dash,
        path_type=path_type,
        # Shell-Quoted List
        shell_quoted_list=shell_quoted_list,
    )


def VersionOption(
    version: Annotated[
        Optional[str],
        Doc(
            """
            Version text to display. If omitted, look up the installed distribution with
            `importlib.metadata.version()`.
            """
        ),
    ] = None,
    *param_decls: Annotated[
        str,
        Doc(
            """
            Option names. Defaults to `--version`.
            """
        ),
    ],
    package_name: Annotated[
        Optional[str],
        Doc(
            """
            Installed distribution name used for automatic version lookup. If omitted,
            infer a package name from the calling module.
            """
        ),
    ] = None,
    prog_name: Annotated[
        Optional[str],
        Doc(
            """
            Program name included in the message. Defaults to the root context's
            invocation name.
            """
        ),
    ] = None,
    message: Annotated[
        Optional[str],
        Doc(
            """
            Percent-format template accepting `%(prog)s`, `%(package)s`, and
            `%(version)s`. Defaults to `%(prog)s, version %(version)s`.
            """
        ),
    ] = None,
    # Option
    help: Annotated[
        Optional[str],
        Doc(
            """
            Help text for the version flag.
            """
        ),
    ] = "Show the version and exit.",
    hidden: Annotated[
        bool,
        Doc(
            """
            Hide the version flag from help output.
            """
        ),
    ] = False,
    group: Annotated[
        Optional[cloup.OptionGroup],
        Doc(
            """
            Cloup option group containing the version flag.
            """
        ),
    ] = None,
) -> Any:
    """Create an eager version flag that prints a message and exits.

    Automatic version lookup uses the installed distribution name, which may
    differ from its Python import name.

    Returns:
        Configuration for the version flag.

    Raises:
        RuntimeError: The installed version cannot be determined when the flag is used.
    """

    if message is None:
        message = _("%(prog)s, version %(version)s")

    if version is None and package_name is None:
        frame = inspect.currentframe()
        f_back = frame.f_back if frame is not None else None
        f_globals = f_back.f_globals if f_back is not None else None
        # break reference cycle
        # https://docs.python.org/3/library/inspect.html#the-interpreter-stack
        del frame

        if f_globals is not None:
            package_name = f_globals.get("__name__")

            if package_name == "__main__":
                package_name = f_globals.get("__package__")  # pragma: no cover

            if package_name:
                package_name = package_name.partition(".")[0]

    def callback(ctx: click.Context, param: click.Parameter, value: bool) -> None:
        if not value or ctx.resilient_parsing:
            return  # pragma: no cover

        nonlocal prog_name
        nonlocal version

        if prog_name is None:
            prog_name = ctx.find_root().info_name

        if version is None and package_name is not None:
            try:
                version = metadata.version(package_name)
            except metadata.PackageNotFoundError:
                raise RuntimeError(
                    f"{package_name!r} is not installed. Try passing 'package_name' instead."
                ) from None

        if version is None:
            raise RuntimeError(  # pragma: no cover
                f"Could not determine the version for {package_name!r} automatically."
            )

        click.echo(
            message % {"prog": prog_name, "package": package_name, "version": version},
            color=ctx.color,
        )
        ctx.exit()

    if not param_decls:
        param_decls = ("--version",)

    return OptionInfo(
        # Parameter
        param_decls=param_decls,
        callback=callback,
        expose_value=False,
        is_eager=True,
        envvar=None,
        # Option
        is_flag=True,
        allow_from_autoenv=False,
        help=help,
        hidden=hidden,
        group=group,
    )


def option_group(
    title: Annotated[
        str,
        Doc(
            """
            Heading displayed for the option group.
            """
        ),
    ],
    *options: Annotated[
        str,
        Doc(
            """
            Python parameter names included in the group, without CLI dashes.
            """
        ),
    ],
    help: Annotated[
        Optional[str],
        Doc(
            """
            Description of the option group.
            """
        ),
    ] = None,
    constraint: Annotated[
        Optional[cloup.constraints.Constraint],
        Doc(
            """
            Cloup constraint applied to the options in this group.
            """
        ),
    ] = None,
    hidden: Annotated[
        bool,
        Doc(
            """
            Hide the group and its options from help output.
            """
        ),
    ] = False,
) -> Callable[[CommandFunctionType], CommandFunctionType]:
    """Group named options on a command and optionally constrain them.

    Apply this decorator below `@app.command()` so its metadata is registered
    with the command.

    Returns:
        A decorator that preserves the command function.

    Raises:
        TypeError: The title is not a string.
        ValueError: No option names were supplied.
    """

    if not isinstance(title, str):
        raise TypeError(
            "the first argument of `@option_group` must be its title, a string; "
            "you probably forgot it"
        )

    if not options:
        raise ValueError("you must provide at least one option")

    def decorator(f: CommandFunctionType) -> CommandFunctionType:
        opt_group = cloup.OptionGroup(
            title, help=help, constraint=constraint, hidden=hidden
        )
        f_obj = cast(Any, f)
        if not hasattr(f, "__opt_groups"):
            f_obj.__opt_groups = []
        f_obj.__opt_groups.append((opt_group, options))
        return f

    return decorator


def constraint(
    constr: Annotated[
        cloup.constraints.Constraint,
        Doc(
            """
            Cloup constraint object to evaluate.
            """
        ),
    ],
    *params: Annotated[
        str,
        Doc(
            """
            Python parameter names to which the constraint applies.
            """
        ),
    ],
) -> Callable[[CommandFunctionType], CommandFunctionType]:
    """Apply a Cloup constraint to named command parameters.

    Returns:
        Cloup's constraint decorator.
    """

    return cloup.constraint(constr, params)
