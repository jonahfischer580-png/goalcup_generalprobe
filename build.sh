#!/bin/sh
# models: CAD -> light baking -> compressed GLB. Usage: ./build.sh hall|detail|step [--fast]
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-/opt/cad/venv/bin/python}
$PY cad/build.py "$@"
[ "$1" = step ] || node tools/compress.mjs 2>/dev/null | grep KB
