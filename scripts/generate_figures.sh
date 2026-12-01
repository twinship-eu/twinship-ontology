#!/bin/bash
# Generate the paper's model figures and export them to PDF.
#
#   scripts/generate_figures.sh [out-dir]      (default: diagrams)
#
# Needs Graphviz (`dot`) and the draw.io desktop app. Set DRAWIO to the draw.io
# executable if it isn't on the PATH or in /Applications.
set -euo pipefail

cd "$(dirname "$0")/.."
OUT_DIR="${1:-diagrams}"

DRAWIO="${DRAWIO:-}"
if [ -z "$DRAWIO" ]; then
  if command -v drawio >/dev/null 2>&1; then
    DRAWIO="drawio"
  elif [ -x "/Applications/draw.io.app/Contents/MacOS/draw.io" ]; then
    DRAWIO="/Applications/draw.io.app/Contents/MacOS/draw.io"
  else
    echo "draw.io not found; set DRAWIO to its executable." >&2
    exit 1
  fi
fi

# Export only the figures generated now, not older files left in the folder
PATHS="$(mktemp)"
trap 'rm -f "$PATHS"' EXIT
uv run python scripts/generate_drawio.py --out-dir "$OUT_DIR" --paths-file "$PATHS"

while IFS= read -r f; do
  "$DRAWIO" --export --format pdf --crop --output "${f%.drawio}.pdf" "$f" >/dev/null
  echo "  ✓ ${f%.drawio}.pdf"
done < "$PATHS"
