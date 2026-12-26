from pathlib import Path

import typer_cloup as typer


def main(files: list[Path], celebration: str):
    for path in files:
        if path.is_file():
            typer.echo(f"This file exists: {path.name}")
            typer.echo(celebration)


if __name__ == "__main__":
    typer.run(main)
