from __future__ import annotations

import numpy as np
import pandas as pd


TEXT_COLUMNS = ("invoice_no", "stock_code", "description", "country", "source_sheet")
RAW_DUPLICATE_COLUMNS = (
    "invoice_no",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "unit_price",
    "customer_id",
    "country",
)


def _clean_text(series: pd.Series, *, upper: bool = False) -> pd.Series:
    cleaned = series.astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    cleaned = cleaned.mask(cleaned.eq(""), pd.NA)
    return cleaned.str.upper() if upper else cleaned


def clean_transactions(raw: pd.DataFrame) -> pd.DataFrame:
    """Standardise the raw rows while keeping questionable records visible."""
    data = raw.copy()
    for column in TEXT_COLUMNS:
        data[column] = _clean_text(
            data[column], upper=column in {"invoice_no", "stock_code"}
        )

    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["unit_price"] = pd.to_numeric(data["unit_price"], errors="coerce")
    data["invoice_date"] = pd.to_datetime(data["invoice_date"], errors="coerce")
    data["customer_id"] = pd.to_numeric(data["customer_id"], errors="coerce").astype("Int64")

    data["invoice_cancel_flag"] = data["invoice_no"].str.startswith("C", na=False)
    data["negative_quantity_flag"] = data["quantity"].lt(0).fillna(False)
    data["duplicate_candidate_flag"] = data.duplicated(
        subset=list(RAW_DUPLICATE_COLUMNS), keep=False
    )

    required_valid = (
        data["invoice_no"].notna()
        & data["stock_code"].notna()
        & data["invoice_date"].notna()
        & data["country"].notna()
        & data["quantity"].notna()
        & data["quantity"].ne(0)
        & data["unit_price"].notna()
        & data["unit_price"].ge(0)
    )
    data["is_valid_line"] = required_valid
    data["analysis_status"] = np.select(
        [
            ~required_valid,
            required_valid & data["invoice_cancel_flag"],
            required_valid
            & ~data["invoice_cancel_flag"]
            & data["negative_quantity_flag"],
            required_valid
            & ~data["invoice_cancel_flag"]
            & data["quantity"].gt(0),
        ],
        ["invalid", "cancellation", "adjustment", "sale"],
        default="review",
    )

    raw_amount = data["quantity"] * data["unit_price"]
    sale_mask = data["analysis_status"].eq("sale")
    cancel_mask = data["analysis_status"].eq("cancellation")
    adjustment_mask = data["analysis_status"].eq("adjustment")
    data["gross_sales_amount"] = np.where(sale_mask, raw_amount.clip(lower=0), 0.0)
    data["cancellation_amount"] = np.where(cancel_mask, raw_amount.abs(), 0.0)
    data["adjustment_amount"] = np.where(adjustment_mask, raw_amount.abs(), 0.0)
    data["net_sales_amount"] = (
        data["gross_sales_amount"] - data["cancellation_amount"]
    )
    data["commercial_units"] = np.where(sale_mask | cancel_mask, data["quantity"], 0)

    data["invoice_date_only"] = data["invoice_date"].dt.normalize()
    data["month"] = data["invoice_date"].dt.to_period("M").astype("string")
    data["customer_known_flag"] = data["customer_id"].notna()
    return data
