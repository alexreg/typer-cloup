#!/usr/bin/env bash -ex

python3 -m mypy --install-types --non-interactive typer_cloup
ruff check typer_cloup tests docs_src
ruff format typer_cloup tests docs_src --check
