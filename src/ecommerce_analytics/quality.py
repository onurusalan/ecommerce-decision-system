from __future__ import annotations

import pandas as pd


def build_quality_report(data: pd.DataFrame) -> pd.DataFrame:
    total = len(data)

    def issue(name: str, mask: pd.Series, severity: str, treatment: str) -> dict[str, object]:
        rows = int(mask.fillna(False).sum())
        return {
            "check": name,
            "affected_rows": rows,
            "affected_pct": rows / total if total else 0.0,
            "severity": severity,
            "treatment": treatment,
        }

    cancel_mismatch = data["invoice_cancel_flag"] ^ data["negative_quantity_flag"]
    records = [
        issue("Missing invoice number", data["invoice_no"].isna(), "Critical", "Exclude from KPI calculations"),
        issue("Unparseable invoice date", data["invoice_date"].isna(), "Critical", "Exclude from time-based KPIs"),
        issue("Missing stock code", data["stock_code"].isna(), "Critical", "Exclude from product analysis"),
        issue("Missing description", data["description"].isna(), "Medium", "Retain; label description as unavailable"),
        issue("Missing customer ID", data["customer_id"].isna(), "Medium", "Retain for sales; exclude from customer KPIs"),
        issue("Missing country", data["country"].isna(), "Critical", "Exclude from country analysis"),
        issue("Zero quantity", data["quantity"].eq(0), "High", "Exclude from KPIs"),
        issue("Negative unit price", data["unit_price"].lt(0), "High", "Exclude from KPIs and review"),
        issue("Zero unit price", data["unit_price"].eq(0), "Low", "Retain as zero-value operational line"),
        issue(
            "Cancellation signal mismatch",
            cancel_mismatch,
            "Medium",
            "Use C-prefix as cancellation authority; classify non-C negative lines as adjustment",
        ),
        issue("Duplicate candidate row", data["duplicate_candidate_flag"], "Low", "Flag only; do not remove without a line identifier"),
        issue("Invalid analysis line", ~data["is_valid_line"], "High", "Exclude from KPI calculations"),
    ]
    return pd.DataFrame.from_records(records)


def assert_quality_gates(data: pd.DataFrame) -> None:
    if data.empty:
        raise AssertionError("Quality gate failed: no rows were loaded.")
    if data["invoice_date"].notna().mean() < 0.99:
        raise AssertionError("Quality gate failed: fewer than 99% of dates are parseable.")
    if data["invoice_no"].notna().mean() < 0.99:
        raise AssertionError("Quality gate failed: fewer than 99% of invoice numbers are present.")
    if not {"sale", "cancellation", "adjustment"}.issubset(
        set(data["analysis_status"].unique())
    ):
        raise AssertionError(
            "Quality gate failed: sale, cancellation or adjustment records are absent."
        )
    valid = data.loc[data["is_valid_line"]]
    if not valid["analysis_status"].isin(["sale", "cancellation", "adjustment"]).all():
        raise AssertionError("Quality gate failed: a valid row has an unknown status.")
    if not valid.loc[valid["analysis_status"].eq("cancellation"), "invoice_cancel_flag"].all():
        raise AssertionError("Quality gate failed: a non-C invoice was classified as cancellation.")
    adjustments = valid.loc[valid["analysis_status"].eq("adjustment")]
    if adjustments["invoice_cancel_flag"].any() or not adjustments[
        "negative_quantity_flag"
    ].all():
        raise AssertionError("Quality gate failed: stock-adjustment classification drifted.")
    identity_delta = (
        valid["net_sales_amount"].sum()
        - (valid["gross_sales_amount"].sum() - valid["cancellation_amount"].sum())
    )
    if abs(float(identity_delta)) > 0.01:
        raise AssertionError("Quality gate failed: net-sales identity does not reconcile.")
