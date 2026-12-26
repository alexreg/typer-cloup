# Testing

Use `typer_cloup.testing.CliRunner` to invoke a `Typer` application without starting
a separate process. It accepts the application itself and returns Click's test
result, including `exit_code`, `output`, and `exception`.

```python
import typer_cloup as typer
from typer_cloup.testing import CliRunner

app = typer.Typer()


@app.command()
def hello(name: str):
    typer.echo(f"Hello {name}")


result = CliRunner().invoke(app, ["Camila"])
assert result.exit_code == 0
assert result.output == "Hello Camila\n"
```

The runner inherits Click's filesystem and environment isolation helpers. See the
[testing tutorial](/tutorial/testing.md) for more examples.

::: typer_cloup.testing.CliRunner
    options:
      members:
        - invoke
