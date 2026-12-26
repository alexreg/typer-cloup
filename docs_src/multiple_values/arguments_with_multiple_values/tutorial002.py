import typer_cloup as typer


def main(
    names: tuple[str, str, str] = typer.Argument(
        ("Harry", "Hermione", "Ron"), help="Select 3 characters to play with"
    ),
):
    for name in names:
        typer.echo(f"Hello {name}")


if __name__ == "__main__":
    typer.run(main)
