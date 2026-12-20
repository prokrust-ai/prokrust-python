#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/generate.sh --check
ruff check scripts src tests examples
ruff format --check scripts src tests examples
mypy --ignore-missing-imports --follow-imports=silent src/prokrust/{_model,models}.py examples/{authoring,training}.py
python -m pytest -q
python -m build --no-isolation
# Install the wheel separately so the editable checkout cannot supply missing files.
consumer=$(mktemp -d)
trap 'rm -rf "$consumer"' EXIT
python -m pip install --no-index --no-deps --target "$consumer" dist/*.whl
python -I - "$consumer" <<'PY'
from importlib.resources import files
from pathlib import Path
import sys

sys.path.insert(0, sys.argv[1])
from prokrust import models

assert Path(models.__file__).is_relative_to(sys.argv[1])
assert files("prokrust").joinpath("py.typed").is_file()
assert models.SyntheticConnectionSpec(seed=1, partitions=2, rows_per_partition=3).rows_per_partition == 3
PY
