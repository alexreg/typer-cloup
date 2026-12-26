import re
from typing import IO, Annotated, Any, Mapping, Optional, Sequence, Union

from annotated_doc import Doc
from click.testing import CliRunner as ClickCliRunner  # noqa
from click.testing import Result

from typer_cloup.main import Typer
from typer_cloup.main import get_command as _get_command


class CliRunner(ClickCliRunner):
    """Click's isolated test runner adapted to accept `Typer` applications."""

    def invoke(  # type: ignore
        self,
        app: Annotated[
            Typer,
            Doc(
                """
                Typer-Cloup application to invoke.
                """
            ),
        ],
        args: Annotated[
            Optional[Union[str, Sequence[str]]],
            Doc(
                """
                Command-line arguments as a string or sequence of strings.
                """
            ),
        ] = None,
        input: Annotated[
            Optional[Union[bytes, str, IO[Any]]],
            Doc(
                """
                Text, bytes, or a stream used as standard input.
                """
            ),
        ] = None,
        env: Annotated[
            Optional[Mapping[str, str]],
            Doc(
                """
                Environment variable overrides for this invocation.
                """
            ),
        ] = None,
        catch_exceptions: Annotated[
            bool,
            Doc(
                """
                Capture ordinary exceptions in the result instead of propagating them.
                """
            ),
        ] = True,
        color: Annotated[
            bool,
            Doc(
                """
                Preserve ANSI color codes in captured output.
                """
            ),
        ] = False,
        **extra: Annotated[
            Any,
            Doc(
                """
                Additional arguments passed to Click's `Command.main()`, such as
                `prog_name` and `standalone_mode`.
                """
            ),
        ],
    ) -> Result:
        """Build and invoke an application, capturing its output and exit status.

        Returns:
            A Click `Result` with captured output, exit status, and any exception.
        """
        use_cli = _get_command(app)
        return super().invoke(
            use_cli,
            args=args,
            input=input,
            env=env,
            catch_exceptions=catch_exceptions,
            color=color,
            **extra,
        )


def columns_match(output: str, *cols: str) -> bool:
    pattern = r" *  ".join(re.escape(col) for col in cols)
    return bool(re.search(pattern, output))
