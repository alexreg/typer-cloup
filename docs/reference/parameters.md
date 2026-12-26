# Parameters

Parameters to our command line interface may be both
[CLI Options](/tutorial/options/index.md) and
[CLI Arguments](/tutorial/arguments/index.md):

```python
from typing import Annotated
import typer_cloup as typer

app = typer.Typer()


@app.command()
def register(
    user: Annotated[str, typer.Argument()],
    age: Annotated[int, typer.Option(min=18)],
    score: Annotated[float, typer.Option(max=100)] = 0,
):
    print(f"User is {user}")
    print(f"--age is {age}")
    print(f"--score is {score}")


if __name__ == "__main__":
    app()
```

::: typer_cloup.Argument

::: typer_cloup.Option

## Version flags

See the [version option tutorial](/tutorial/options/version.md).

::: typer_cloup.VersionOption
    options:
      heading_level: 3

## Shell-quoted lists

With `shell_quoted_list=True`, `'Joe Bloggs' Camila` is parsed as
`["Joe Bloggs", "Camila"]`. Values from an environment variable use the same splitting.

::: typer_cloup.ShellQuotedList
    options:
      heading_level: 3
      members: []
