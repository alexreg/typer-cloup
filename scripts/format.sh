#!/usr/bin/env bash -ex

ruff check typer_cloup tests docs_src scripts --fix
ruff format typer_cloup tests docs_src scripts
