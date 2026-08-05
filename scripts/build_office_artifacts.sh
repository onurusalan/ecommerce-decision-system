#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

ARTIFACT_NODE_BIN="${ARTIFACT_NODE_BIN:-node}"
ARTIFACT_NODE_MODULES="${ARTIFACT_NODE_MODULES:-${NODE_PATH:-}}"

if ! NODE_PATH="$ARTIFACT_NODE_MODULES" "$ARTIFACT_NODE_BIN" -e "require('@oai/artifact-tool')" >/dev/null 2>&1; then
  echo "@oai/artifact-tool is not available. The repository includes prebuilt XLSX/PPTX outputs."
  echo "To rebuild them, set ARTIFACT_NODE_BIN and ARTIFACT_NODE_MODULES to a Codex artifact runtime."
  exit 0
fi

NODE_PATH="$ARTIFACT_NODE_MODULES" "$ARTIFACT_NODE_BIN" scripts/build_workbook.mjs
NODE_PATH="$ARTIFACT_NODE_MODULES" "$ARTIFACT_NODE_BIN" scripts/build_presentation.mjs
.venv/bin/python scripts/validate_outputs.py
