from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

import pandas as pd


REQUIRED_COLUMNS = {
    "invoice_no",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "unit_price",
    "customer_id",
    "country",
}


def _normalise_header(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).strip().lower())


COLUMN_ALIASES = {
    "invoice": "invoice_no",
    "invoiceno": "invoice_no",
    "stockcode": "stock_code",
    "description": "description",
    "quantity": "quantity",
    "invoicedate": "invoice_date",
    "price": "unit_price",
    "unitprice": "unit_price",
    "customerid": "customer_id",
    "country": "country",
}


def canonicalise_columns(columns: Iterable[object]) -> dict[object, str]:
    mapping: dict[object, str] = {}
    for original in columns:
        normalised = _normalise_header(original)
        if normalised in COLUMN_ALIASES:
            mapping[original] = COLUMN_ALIASES[normalised]
    return mapping


def read_source_workbook(path: Path) -> pd.DataFrame:
    """Read every source sheet and preserve provenance at row level."""
    if not path.exists():
        raise FileNotFoundError(f"Source workbook not found: {path}")

    frames: list[pd.DataFrame] = []
    with pd.ExcelFile(path, engine="openpyxl") as workbook:
        for sheet_name in workbook.sheet_names:
            frame = pd.read_excel(workbook, sheet_name=sheet_name)
            frame = frame.rename(columns=canonicalise_columns(frame.columns))
            missing = REQUIRED_COLUMNS.difference(frame.columns)
            if missing:
                missing_text = ", ".join(sorted(missing))
                raise ValueError(f"Sheet '{sheet_name}' is missing columns: {missing_text}")
            frame = frame[list(sorted(REQUIRED_COLUMNS))].copy()
            frame["source_sheet"] = str(sheet_name)
            frame["source_row"] = range(2, len(frame) + 2)
            frames.append(frame)

    if not frames:
        raise ValueError("The source workbook contains no readable sheets.")
    return pd.concat(frames, ignore_index=True)
