#!/usr/bin/env bash -e

uv build
uv publish "$@"
