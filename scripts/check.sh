#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/generate.sh --check
ruff check scripts src tests examples
ruff format --check scripts src tests examples
python -m pytest -q
python -m build --no-isolation
