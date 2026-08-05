from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def build_star_schema(data: pd.DataFrame) -> dict[str, pd.DataFrame]:
    valid = data.loc[data["is_valid_line"]].copy()

    dates = valid["invoice_date_only"].dropna().drop_duplicates().sort_values()
    dim_date = pd.DataFrame({"calendar_date": dates})
    dim_date["date_key"] = dim_date["calendar_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["calendar_date"].dt.year
    dim_date["quarter"] = dim_date["calendar_date"].dt.quarter
    dim_date["month_number"] = dim_date["calendar_date"].dt.month
    dim_date["month_name"] = dim_date["calendar_date"].dt.month_name()
    dim_date["year_month"] = dim_date["calendar_date"].dt.strftime("%Y-%m")
    dim_date["week_number"] = dim_date["calendar_date"].dt.isocalendar().week.astype(int)
    dim_date["day_name"] = dim_date["calendar_date"].dt.day_name()
    dim_date["is_weekend"] = dim_date["calendar_date"].dt.dayofweek.ge(5)
    dim_date = dim_date[
        [
            "date_key",
            "calendar_date",
            "year",
            "quarter",
            "month_number",
            "month_name",
            "year_month",
            "week_number",
            "day_name",
            "is_weekend",
        ]
    ]

    product_rows = (
        valid.loc[valid["stock_code"].notna(), ["stock_code", "description", "invoice_date"]]
        .sort_values("invoice_date")
        .drop_duplicates("stock_code", keep="last")
        .sort_values("stock_code")
        .reset_index(drop=True)
    )
    product_rows["description"] = product_rows["description"].fillna("Description unavailable")
    product_rows.insert(0, "product_key", range(1, len(product_rows) + 1))
    dim_product = product_rows[["product_key", "stock_code", "description"]]

    customer_ids = (
        valid["customer_id"].dropna().drop_duplicates().astype(int).sort_values().tolist()
    )
    dim_customer = pd.DataFrame(
        {
            "customer_key": range(1, len(customer_ids) + 1),
            "customer_id": customer_ids,
        }
    )
    unknown_customer = pd.DataFrame({"customer_key": [0], "customer_id": [pd.NA]})
    dim_customer = pd.concat([unknown_customer, dim_customer], ignore_index=True)

    countries = valid["country"].dropna().drop_duplicates().sort_values().tolist()
    dim_country = pd.DataFrame(
        {"country_key": range(1, len(countries) + 1), "country": countries}
    )

    date_map = dict(zip(dim_date["calendar_date"], dim_date["date_key"]))
    product_map = dict(zip(dim_product["stock_code"], dim_product["product_key"]))
    customer_map = dict(
        zip(
            dim_customer.loc[dim_customer["customer_key"].ne(0), "customer_id"].astype(int),
            dim_customer.loc[dim_customer["customer_key"].ne(0), "customer_key"],
        )
    )
    country_map = dict(zip(dim_country["country"], dim_country["country_key"]))

    fact = pd.DataFrame(
        {
            "transaction_line_key": range(1, len(valid) + 1),
            "invoice_no": valid["invoice_no"].astype("string"),
            "invoice_timestamp": valid["invoice_date"],
            "date_key": valid["invoice_date_only"].map(date_map).astype(int),
            "product_key": valid["stock_code"].map(product_map).astype(int),
            "customer_key": valid["customer_id"].map(customer_map).fillna(0).astype(int),
            "country_key": valid["country"].map(country_map).astype(int),
            "quantity": valid["quantity"],
            "unit_price": valid["unit_price"],
            "gross_sales_amount": valid["gross_sales_amount"],
            "cancellation_amount": valid["cancellation_amount"],
            "adjustment_amount": valid["adjustment_amount"],
            "net_sales_amount": valid["net_sales_amount"],
            "commercial_units": valid["commercial_units"],
            "analysis_status": valid["analysis_status"].astype("string"),
            "source_sheet": valid["source_sheet"].astype("string"),
            "source_row": valid["source_row"].astype(int),
        }
    )
    return {
        "dim_date": dim_date,
        "dim_product": dim_product,
        "dim_customer": dim_customer,
        "dim_country": dim_country,
        "fact_transactions": fact,
    }


def save_star_schema_csv(tables: dict[str, pd.DataFrame], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(output_dir / f"{name}.csv.gz", index=False, compression="gzip")


def write_sqlite(tables: dict[str, pd.DataFrame], database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        for name in ("dim_date", "dim_product", "dim_customer", "dim_country"):
            table = tables[name].copy()
            if name == "dim_date":
                table["calendar_date"] = table["calendar_date"].dt.strftime("%Y-%m-%d")
                table["is_weekend"] = table["is_weekend"].astype(int)
            table.to_sql(name, connection, if_exists="replace", index=False)

        fact = tables["fact_transactions"].copy()
        fact["invoice_timestamp"] = fact["invoice_timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
        fact.to_sql(
            "fact_transactions",
            connection,
            if_exists="replace",
            index=False,
            chunksize=25_000,
        )
        connection.executescript(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_fact_line_key
                ON fact_transactions(transaction_line_key);
            CREATE INDEX IF NOT EXISTS idx_fact_invoice
                ON fact_transactions(invoice_no);
            CREATE INDEX IF NOT EXISTS idx_fact_date
                ON fact_transactions(date_key);
            CREATE INDEX IF NOT EXISTS idx_fact_product
                ON fact_transactions(product_key);
            CREATE INDEX IF NOT EXISTS idx_fact_customer
                ON fact_transactions(customer_key);
            CREATE INDEX IF NOT EXISTS idx_fact_country
                ON fact_transactions(country_key);

            DROP VIEW IF EXISTS v_order_summary;
            CREATE VIEW v_order_summary AS
            SELECT
                invoice_no,
                MIN(invoice_timestamp) AS invoice_timestamp,
                customer_key,
                country_key,
                SUM(gross_sales_amount) AS gross_sales_amount,
                SUM(cancellation_amount) AS cancellation_amount,
                SUM(adjustment_amount) AS adjustment_amount,
                SUM(net_sales_amount) AS net_sales_amount,
                MAX(CASE WHEN analysis_status = 'sale' THEN 1 ELSE 0 END) AS has_sale,
                MAX(CASE WHEN analysis_status = 'cancellation' THEN 1 ELSE 0 END) AS has_cancellation,
                MAX(CASE WHEN analysis_status = 'adjustment' THEN 1 ELSE 0 END) AS has_adjustment
            FROM fact_transactions
            GROUP BY invoice_no, customer_key, country_key;

            DROP VIEW IF EXISTS v_monthly_kpis;
            CREATE VIEW v_monthly_kpis AS
            SELECT
                d.year_month,
                SUM(f.gross_sales_amount) AS gross_sales_amount,
                SUM(f.cancellation_amount) AS cancellation_amount,
                SUM(f.adjustment_amount) AS adjustment_amount,
                SUM(f.net_sales_amount) AS net_sales_amount,
                COUNT(DISTINCT CASE WHEN f.analysis_status = 'sale' THEN f.invoice_no END)
                    AS completed_orders,
                COUNT(DISTINCT CASE WHEN f.analysis_status = 'cancellation' THEN f.invoice_no END)
                    AS cancellation_orders
            FROM fact_transactions f
            JOIN dim_date d ON f.date_key = d.date_key
            GROUP BY d.year_month;
            """
        )
