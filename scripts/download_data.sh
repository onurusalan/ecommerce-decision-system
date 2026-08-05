#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE_DIR="$PROJECT_DIR/data/raw/source"
WORKBOOK="$SOURCE_DIR/online_retail_II.xlsx"
ARCHIVE="$SOURCE_DIR/online_retail_ii.zip"
SOURCE_URL="https://archive.ics.uci.edu/static/public/502/online%2Bretail%2Bii.zip"

mkdir -p "$SOURCE_DIR"
if [[ -s "$WORKBOOK" ]]; then
  echo "Source workbook already exists: $WORKBOOK"
  exit 0
fi

TEMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TEMP_DIR"' EXIT

echo "Downloading Online Retail II from UCI..."
curl --fail --location --retry 4 --retry-delay 2 "$SOURCE_URL" --output "$TEMP_DIR/source.zip"
unzip -t "$TEMP_DIR/source.zip"
unzip "$TEMP_DIR/source.zip" -d "$TEMP_DIR/extracted"
mv "$TEMP_DIR/source.zip" "$ARCHIVE"
mv "$TEMP_DIR/extracted/online_retail_II.xlsx" "$WORKBOOK"
shasum -a 256 "$WORKBOOK" "$ARCHIVE"
