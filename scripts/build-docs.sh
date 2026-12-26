#!/usr/bin/env bash -e

python scripts/docs.py build
python scripts/docs.py generate-readme
