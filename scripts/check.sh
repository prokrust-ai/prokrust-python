#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/generate.sh --check
ruff check scripts src tests
ruff format --check scripts src tests
python -m pytest -q
python -m build --no-isolation
