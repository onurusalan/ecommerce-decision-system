#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

./scripts/download_data.sh

if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi

.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=src MPLCONFIGDIR="${TMPDIR:-/tmp}/project01-matplotlib" \
  .venv/bin/python -m ecommerce_analytics.pipeline

./scripts/build_office_artifacts.sh
.venv/bin/python scripts/validate_outputs.py
.venv/bin/python scripts/audit_consistency.py

echo "Project build complete. Final outputs are in outputs/, reports/ and data/processed/."
