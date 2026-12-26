import typer_cloup as typer


def main(number: list[float] = typer.Option([])):
    typer.echo(f"The sum is {sum(number)}")


if __name__ == "__main__":
    typer.run(main)
