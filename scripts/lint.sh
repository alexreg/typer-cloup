#!/usr/bin/env bash

set -ex

mypy typer_cloup
ty check typer_cloup
ruff check typer_cloup tests docs_src scripts
ruff format typer_cloup tests docs_src scripts --check
