from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
TOLERANCE = 0.01


@dataclass(frozen=True)
class AuditCheck:
    name: str
    passed: bool
    evidence: str


def close(actual: float, expected: float, tolerance: float = TOLERANCE) -> bool:
    return abs(float(actual) - float(expected)) <= tolerance


def money(value: float) -> str:
    return f"£{float(value):,.2f}"


def audit() -> list[AuditCheck]:
    metrics = json.loads((ROOT / "reports" / "metrics.json").read_text(encoding="utf-8"))
    checks: list[AuditCheck] = []

    def record(name: str, passed: bool, evidence: str) -> None:
        checks.append(AuditCheck(name, bool(passed), evidence))

    clean = pd.read_csv(
        ROOT / "data" / "processed" / "transactions_clean.csv.gz",
        usecols=[
            "invoice_no",
            "quantity",
            "unit_price",
            "is_valid_line",
            "invoice_cancel_flag",
            "analysis_status",
            "gross_sales_amount",
            "cancellation_amount",
            "adjustment_amount",
            "net_sales_amount",
        ],
        low_memory=False,
    )
    valid = clean.loc[clean["is_valid_line"]]
    cancellations = valid.loc[valid["analysis_status"].eq("cancellation")]
    adjustments = valid.loc[valid["analysis_status"].eq("adjustment")]
    commercial = valid.loc[valid["analysis_status"].isin(["sale", "cancellation"])]

    record(
        "Source and validity row counts",
        len(clean) == metrics["source_rows"]
        and len(valid) == metrics["valid_lines"]
        and len(clean) - len(valid) == metrics["invalid_lines"],
        f"{len(clean):,} source; {len(valid):,} valid; {len(clean) - len(valid):,} invalid",
    )
    record(
        "UCI C-prefix cancellation rule",
        cancellations["invoice_cancel_flag"].all()
        and not valid.loc[
            valid["analysis_status"].ne("cancellation"), "invoice_cancel_flag"
        ].any(),
        f"{len(cancellations):,} cancellation lines; every cancellation invoice begins C",
    )
    record(
        "Non-C negative lines separated as adjustments",
        len(adjustments) == metrics["stock_adjustment_lines"]
        and adjustments["quantity"].lt(0).all()
        and not adjustments["invoice_cancel_flag"].any(),
        f"{len(adjustments):,} lines across {adjustments['invoice_no'].nunique():,} invoices",
    )

    cancellation_orders = cancellations["invoice_no"].nunique()
    commercial_orders = commercial["invoice_no"].nunique()
    calculated_invoice_rate = cancellation_orders / commercial_orders
    record(
        "Cancellation invoice KPI denominator",
        cancellation_orders == metrics["cancellation_orders"]
        and close(calculated_invoice_rate, metrics["cancellation_invoice_rate"], 1e-12),
        f"{cancellation_orders:,} / {commercial_orders:,} = {calculated_invoice_rate:.4%}",
    )

    gross = valid["gross_sales_amount"].sum()
    cancellation_amount = valid["cancellation_amount"].sum()
    net = valid["net_sales_amount"].sum()
    record(
        "Line-level monetary controls",
        close(gross, metrics["gross_sales"])
        and close(cancellation_amount, metrics["cancellation_amount"])
        and close(net, metrics["net_sales"])
        and close(net, gross - cancellation_amount),
        f"{money(gross)} − {money(cancellation_amount)} = {money(net)}",
    )
    record(
        "Adjustment value isolated from commercial KPIs",
        close(adjustments["adjustment_amount"].sum(), metrics["stock_adjustment_amount"])
        and close(adjustments["gross_sales_amount"].sum(), 0)
        and close(adjustments["cancellation_amount"].sum(), 0)
        and close(adjustments["net_sales_amount"].sum(), 0),
        f"Recorded adjustment value: {money(adjustments['adjustment_amount'].sum())}",
    )

    database = ROOT / "data" / "processed" / "ecommerce_analytics.sqlite"
    with sqlite3.connect(database) as connection:
        db = connection.execute(
            """
            SELECT COUNT(*), SUM(gross_sales_amount), SUM(cancellation_amount),
                   SUM(adjustment_amount), SUM(net_sales_amount),
                   COUNT(DISTINCT CASE WHEN analysis_status = 'cancellation' THEN invoice_no END),
                   COUNT(DISTINCT CASE WHEN analysis_status = 'adjustment' THEN invoice_no END)
            FROM fact_transactions
            """
        ).fetchone()
        invalid_status_rows = connection.execute(
            """
            SELECT COUNT(*) FROM fact_transactions
            WHERE (analysis_status = 'cancellation' AND invoice_no NOT LIKE 'C%')
               OR (analysis_status = 'adjustment' AND (invoice_no LIKE 'C%' OR quantity >= 0))
               OR (analysis_status = 'sale' AND (invoice_no LIKE 'C%' OR quantity <= 0))
            """
        ).fetchone()[0]
    record(
        "SQLite fact model reconciliation",
        db[0] == metrics["valid_lines"]
        and close(db[1], metrics["gross_sales"])
        and close(db[2], metrics["cancellation_amount"])
        and close(db[3], metrics["stock_adjustment_amount"])
        and close(db[4], metrics["net_sales"])
        and db[5] == metrics["cancellation_orders"]
        and db[6] == metrics["stock_adjustment_invoices"]
        and invalid_status_rows == 0,
        f"{db[0]:,} fact rows; 0 status-rule violations; monetary totals match",
    )

    for filename, label in [
        ("monthly_kpis.csv", "Monthly report"),
        ("country_performance.csv", "Country report"),
        ("product_performance.csv", "Stock-code report"),
    ]:
        report = pd.read_csv(ROOT / "reports" / filename)
        record(
            f"{label} reconciliation",
            close(report["gross_sales"].sum(), metrics["gross_sales"])
            and close(report["cancellation_amount"].sum(), metrics["cancellation_amount"])
            and close(report["net_sales"].sum(), metrics["net_sales"]),
            "Gross, cancellation and net columns reconcile to executive totals",
        )

    public_customers = pd.read_csv(ROOT / "reports" / "customer_performance.csv")
    record(
        "Public customer reference protection",
        "customer_id" not in public_customers.columns
        and "customer_ref" in public_customers.columns
        and public_customers["customer_ref"].str.fullmatch(r"CUST-\d{4}").all()
        and public_customers["customer_ref"].is_unique,
        f"{len(public_customers):,} unique CUST-#### references; source customer ID absent",
    )

    workbook = load_workbook(
        ROOT / "outputs" / "PROJE_01_ECOMMERCE_DECISION_SYSTEM.xlsx",
        data_only=False,
        read_only=True,
    )
    workbook_values = load_workbook(
        ROOT / "outputs" / "PROJE_01_ECOMMERCE_DECISION_SYSTEM.xlsx",
        data_only=True,
        read_only=True,
    )
    controls = workbook["Control Totals"]
    control_values = workbook_values["Control Totals"]
    record(
        "Excel control totals",
        controls["B6"].value == metrics["source_rows"]
        and controls["B7"].value == metrics["valid_lines"]
        and controls["B8"].value == metrics["invalid_lines"]
        and close(controls["B9"].value, metrics["gross_sales"])
        and close(controls["B10"].value, metrics["cancellation_amount"])
        and close(controls["B11"].value, metrics["net_sales"])
        and controls["B14"].value == metrics["completed_orders"]
        and close(controls["B15"].value, metrics["average_order_value"])
        and controls["B12"].value == "=ROUND(B9-B10,2)"
        and controls["B13"].value == "=B12-B11"
        and controls["B16"].value == "=ROUND(B9/B14,2)"
        and controls["B17"].value == "=B16-B15"
        and controls["B18"].value == "=B10/B9"
        and close(
            control_values["B18"].value,
            metrics["cancellation_value_rate"],
            1e-10,
        )
        and "Stock Code Analysis" in workbook.sheetnames,
        "Workbook values match metrics.json; stock-code terminology is explicit",
    )
    workbook.close()
    workbook_values.close()
    return checks


def write_report(checks: list[AuditCheck]) -> Path:
    passed = sum(check.passed for check in checks)
    status = "PASS" if passed == len(checks) else "FAIL"
    rows = "\n".join(
        f"| {check.name} | {'Pass' if check.passed else 'Fail'} | {check.evidence} |"
        for check in checks
    )
    report = f"""# Consistency Audit

**Overall result: {status} — {passed}/{len(checks)} automated checks passed.**

This report tests internal and cross-artifact consistency. It does not claim that historical observations are universally causal or representative of a current retailer.

| Check | Status | Evidence |
|---|---|---|
{rows}

## Governed interpretation

- UCI defines an invoice beginning with `C` as a cancellation; only those valid invoice lines feed cancellation KPIs.
- Valid negative-quantity lines without `C` are retained as stock adjustments and excluded from cancellation invoice/value metrics.
- Stock-code rankings retain postage/service/charge codes because no authoritative merchandise taxonomy is available.
- Net sales is gross sales less recorded cancellation amount; it is not profit, recognised revenue or causal impact.
"""
    path = ROOT / "reports" / "CONSISTENCY_AUDIT.md"
    path.write_text(report, encoding="utf-8")
    return path


def main() -> None:
    checks = audit()
    path = write_report(checks)
    failures = [check.name for check in checks if not check.passed]
    if failures:
        raise AssertionError("Consistency audit failed: " + ", ".join(failures))
    print(f"Consistency audit passed: {len(checks)}/{len(checks)} checks. Report: {path}")


if __name__ == "__main__":
    main()
