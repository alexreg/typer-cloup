# Groups and constraints

Typer-Cloup supports Cloup's option groups, command help sections, aliases, and
constraints. Commands can specify `aliases`, `section`, and `constraints` through
[`Typer.command()`](typer.md#typer_cloup.Typer.command). Applications and sub-apps
also accept Cloup formatting and constraint settings.

Options can share a Cloup `OptionGroup` through the `group` parameter, or use the
`@option_group()` decorator. The option names passed to the decorator are Python
parameter names, such as `username`, rather than CLI spellings such as `--username`.

```python
from cloup.constraints import mutually_exclusive

import typer_cloup as typer

app = typer.Typer()


@app.command()
@typer.option_group("Output", "json", "text", constraint=mutually_exclusive)
def main(json: bool = False, text: bool = False):
    typer.echo(f"json={json}, text={text}")
```

::: typer_cloup.option_group

::: typer_cloup.constraint

Use Cloup's
[constraint reference](https://cloup.readthedocs.io/en/stable/constraints.html) for the
available constraint objects and their semantics.
