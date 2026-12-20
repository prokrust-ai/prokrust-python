#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in --check|"") ;; *) echo "Usage: $0 [--check]" >&2; exit 2 ;; esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
revision=$(jq -r .control.revision sdk.lock.json)
curl --retry 3 -fsSL "https://codeload.github.com/prokrust-ai/control-proto/tar.gz/$revision" -o "$tmp/source.tgz"
tar -xzf "$tmp/source.tgz" -C "$tmp"
root="$tmp/control-proto-$revision"
test "$(cat "$root/buf.commit")" = "$(jq -r .control.commit sdk.lock.json)"
mkdir "$tmp/gen"
python -m grpc_tools.protoc -I "$root/proto" --python_out="$tmp/gen" --pyi_out="$tmp/gen" \
  --connectrpc_out=protobuf=google:"$tmp/gen" "$root"/proto/prokrust/api/v1alpha1/*.proto
# Avoid trailing spaces emitted by the plugin.
python - "$tmp/gen" <<'PY'
from pathlib import Path
import sys
for path in Path(sys.argv[1]).rglob("*.py*"):
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
PY
python scripts/generate_models.py "$@"
python scripts/sync.py "$@"
if [[ ${1:-} == --check ]]; then
    diff -ru -x __pycache__ src/prokrust/api "$tmp/gen/prokrust/api"
else
    cp -R "$tmp/gen/prokrust/." src/prokrust/
fi
