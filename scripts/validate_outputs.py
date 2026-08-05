from __future__ import annotations

import json
import sqlite3
import warnings
import zipfile
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]


def close(actual: float, expected: float, tolerance: float = 0.01) -> None:
    if abs(actual - expected) > tolerance:
        raise AssertionError(f"Expected {expected}, received {actual}")


def validate_database(metrics: dict[str, object]) -> None:
    database = ROOT / "data" / "processed" / "ecommerce_analytics.sqlite"
    with sqlite3.connect(database) as connection:
        row = connection.execute(
            """
            SELECT COUNT(*), SUM(gross_sales_amount), SUM(cancellation_amount),
                   SUM(net_sales_amount)
            FROM fact_transactions
            """
        ).fetchone()
        assert row[0] == metrics["valid_lines"]
        close(row[1], metrics["gross_sales"])
        close(row[2], metrics["cancellation_amount"])
        close(row[3], metrics["net_sales"])
        close(row[3], row[1] - row[2])

        dimension_checks = {
            "dim_date": "date_key",
            "dim_product": "product_key",
            "dim_customer": "customer_key",
            "dim_country": "country_key",
        }
        for table, key in dimension_checks.items():
            orphans = connection.execute(
                f"SELECT COUNT(*) FROM fact_transactions f "
                f"LEFT JOIN {table} d ON f.{key} = d.{key} WHERE d.{key} IS NULL"
            ).fetchone()[0]
            assert orphans == 0, f"{table} has {orphans} orphan keys"


def validate_workbook() -> None:
    workbook_path = ROOT / "outputs" / "PROJE_01_ECOMMERCE_DECISION_SYSTEM.xlsx"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        workbook = load_workbook(workbook_path, data_only=False, read_only=False)
    expected = {
        "Guide",
        "Executive Summary",
        "Monthly Trend",
        "Country Analysis",
        "Stock Code Analysis",
        "Customer Analysis",
        "Cancellation Analysis",
        "Data Quality",
        "Control Totals",
        "KPI Dictionary",
        "Source & Limits",
    }
    assert set(workbook.sheetnames) == expected
    controls = workbook["Control Totals"]
    assert controls["B12"].value == "=ROUND(B9-B10,2)"
    assert controls["B13"].value == "=B12-B11"
    assert controls["B16"].value == "=ROUND(B9/B14,2)"
    assert controls["B18"].value == "=B10/B9"
    assert workbook["Executive Summary"]["A6"].value == "='Control Totals'!B11/1000000"
    assert workbook["Monthly Trend"]["B6"].number_format.startswith("£")


def validate_presentation() -> None:
    deck_path = ROOT / "outputs" / "PROJE_01_EXECUTIVE_PRESENTATION.pptx"
    with zipfile.ZipFile(deck_path) as archive:
        names = archive.namelist()
        slides = [name for name in names if name.startswith("ppt/slides/slide") and name.endswith(".xml")]
        notes = [name for name in names if name.startswith("ppt/notesSlides/notesSlide") and name.endswith(".xml")]
        assert len(slides) == 10
        assert len(notes) == 10
        for note in notes:
            text = archive.read(note).decode("utf-8")
            assert "[Sources]" in text and "[/Sources]" in text


def validate_reports() -> None:
    required = [
        ROOT / "reports" / "executive_dashboard.png",
        ROOT / "reports" / "executive_dashboard.html",
        ROOT / "reports" / "FINDINGS.md",
        ROOT / "reports" / "MANAGEMENT_RECOMMENDATIONS.md",
    ]
    for path in required:
        assert path.exists() and path.stat().st_size > 0, f"Missing or empty output: {path}"


def main() -> None:
    metrics = json.loads((ROOT / "reports" / "metrics.json").read_text(encoding="utf-8"))
    validate_database(metrics)
    validate_workbook()
    validate_presentation()
    validate_reports()
    print("Output validation passed: database, workbook, presentation and reports.")


if __name__ == "__main__":
    main()
