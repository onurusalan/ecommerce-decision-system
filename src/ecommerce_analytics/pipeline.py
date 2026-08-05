from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from .analytics import (
    calculate_metrics,
    cancellation_analysis,
    country_performance,
    customer_performance,
    monthly_kpis,
    product_performance,
    public_customer_view,
)
from .config import ProjectPaths, SOURCE_FILENAME, project_root
from .ingest import read_source_workbook
from .model import build_star_schema, save_star_schema_csv, write_sqlite
from .quality import assert_quality_gates, build_quality_report
from .reporting import (
    build_findings_markdown,
    build_recommendations_markdown,
    write_json,
    write_markdown,
)
from .transform import clean_transactions
from .visuals import build_dashboard, build_html_dashboard


def _json_records(frame):
    return json.loads(frame.to_json(orient="records", date_format="iso"))


def run(root: Path, source: Path | None = None) -> None:
    started = time.perf_counter()
    paths = ProjectPaths.from_root(root)
    paths.ensure_directories()
    source_path = source or paths.raw / SOURCE_FILENAME

    print(f"[1/7] Reading source workbook: {source_path}")
    raw = read_source_workbook(source_path)
    print(f"      Loaded {len(raw):,} rows")

    print("[2/7] Cleaning and classifying transaction lines")
    clean = clean_transactions(raw)
    assert_quality_gates(clean)
    quality = build_quality_report(clean)

    print("[3/7] Calculating KPIs and decision tables")
    metrics = calculate_metrics(clean).to_dict()
    monthly = monthly_kpis(clean)
    countries = country_performance(clean)
    products = product_performance(clean)
    customers = customer_performance(clean)
    public_customers = public_customer_view(customers)
    cancellations = cancellation_analysis(clean)

    print("[4/7] Persisting auditable report tables")
    clean.to_csv(paths.processed / "transactions_clean.csv.gz", index=False, compression="gzip")
    quality.to_csv(paths.reports / "data_quality_summary.csv", index=False)
    monthly.to_csv(paths.reports / "monthly_kpis.csv", index=False)
    countries.to_csv(paths.reports / "country_performance.csv", index=False)
    products.to_csv(paths.reports / "product_performance.csv", index=False)
    public_customers.to_csv(paths.reports / "customer_performance.csv", index=False)
    cancellations.to_csv(paths.reports / "cancellation_analysis.csv", index=False)
    write_json(metrics, paths.reports / "metrics.json")
    write_json(
        {
            "metrics": metrics,
            "monthly": _json_records(monthly),
            "countries": _json_records(countries),
            "products": _json_records(products.head(100)),
            "customers": _json_records(public_customers.head(100)),
            "segments": _json_records(
                customers.groupby("segment", observed=True)
                .agg(
                    customers=("customer_id", "nunique"),
                    gross_sales=("gross_sales", "sum"),
                    cancellation_amount=("cancellation_amount", "sum"),
                    net_sales=("net_sales", "sum"),
                )
                .reset_index()
                .sort_values("net_sales", ascending=False)
            ),
            "cancellations": _json_records(cancellations.head(100)),
            "quality": _json_records(quality),
        },
        paths.reports / "artifact_payload.json",
    )

    print("[5/7] Building star schema and SQLite analytical model")
    tables = build_star_schema(clean)
    save_star_schema_csv(tables, paths.processed)
    write_sqlite(tables, paths.processed / "ecommerce_analytics.sqlite")

    print("[6/7] Creating decision narrative and dashboard")
    findings = build_findings_markdown(metrics, monthly, countries, products, customers)
    recommendations = build_recommendations_markdown(metrics, countries, products, customers)
    write_markdown(findings, paths.reports / "FINDINGS.md")
    write_markdown(recommendations, paths.reports / "MANAGEMENT_RECOMMENDATIONS.md")
    dashboard_png = paths.reports / "executive_dashboard.png"
    build_dashboard(metrics, monthly, countries, products, dashboard_png)
    build_html_dashboard(metrics, dashboard_png, paths.reports / "executive_dashboard.html")

    elapsed = time.perf_counter() - started
    print(f"[7/7] Complete in {elapsed:.1f}s")
    print(f"      Reports: {paths.reports}")
    print(f"      Database: {paths.processed / 'ecommerce_analytics.sqlite'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Project 01 analytics package.")
    parser.add_argument("--root", type=Path, default=project_root())
    parser.add_argument("--source", type=Path, default=None)
    arguments = parser.parse_args()
    run(arguments.root, arguments.source)


if __name__ == "__main__":
    main()
