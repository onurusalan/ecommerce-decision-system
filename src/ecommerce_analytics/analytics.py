from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ExecutiveMetrics:
    source_rows: int
    valid_lines: int
    invalid_lines: int
    date_min: str
    date_max: str
    gross_sales: float
    cancellation_amount: float
    net_sales: float
    completed_orders: int
    cancellation_orders: int
    stock_adjustment_lines: int
    stock_adjustment_invoices: int
    stock_adjustment_amount: float
    average_order_value: float
    active_customers: int
    repeat_customer_rate: float
    cancellation_value_rate: float
    cancellation_invoice_rate: float
    known_customer_sales_coverage: float
    countries: int
    products: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _safe_ratio(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def calculate_metrics(data: pd.DataFrame) -> ExecutiveMetrics:
    valid = data.loc[data["is_valid_line"]]
    sales = valid.loc[valid["analysis_status"].eq("sale")]
    cancellations = valid.loc[valid["analysis_status"].eq("cancellation")]
    adjustments = valid.loc[valid["analysis_status"].eq("adjustment")]

    completed_orders = int(sales["invoice_no"].nunique())
    cancellation_orders = int(cancellations["invoice_no"].nunique())
    commercial_orders = int(
        pd.concat([sales["invoice_no"], cancellations["invoice_no"]], ignore_index=True)
        .nunique()
    )
    gross_sales = float(sales["gross_sales_amount"].sum())
    cancellation_amount = float(cancellations["cancellation_amount"].sum())
    known_customer_sales = float(
        sales.loc[sales["customer_id"].notna(), "gross_sales_amount"].sum()
    )

    customer_orders = (
        sales.loc[sales["customer_id"].notna()]
        .groupby("customer_id", observed=True)["invoice_no"]
        .nunique()
    )
    active_customers = int(len(customer_orders))
    repeat_customer_rate = _safe_ratio(float(customer_orders.ge(2).sum()), active_customers)

    min_date = valid["invoice_date"].min()
    max_date = valid["invoice_date"].max()
    return ExecutiveMetrics(
        source_rows=int(len(data)),
        valid_lines=int(data["is_valid_line"].sum()),
        invalid_lines=int((~data["is_valid_line"]).sum()),
        date_min=min_date.strftime("%Y-%m-%d") if pd.notna(min_date) else "",
        date_max=max_date.strftime("%Y-%m-%d") if pd.notna(max_date) else "",
        gross_sales=gross_sales,
        cancellation_amount=cancellation_amount,
        net_sales=gross_sales - cancellation_amount,
        completed_orders=completed_orders,
        cancellation_orders=cancellation_orders,
        stock_adjustment_lines=int(len(adjustments)),
        stock_adjustment_invoices=int(adjustments["invoice_no"].nunique()),
        stock_adjustment_amount=float(adjustments["adjustment_amount"].sum()),
        average_order_value=_safe_ratio(gross_sales, completed_orders),
        active_customers=active_customers,
        repeat_customer_rate=repeat_customer_rate,
        cancellation_value_rate=_safe_ratio(cancellation_amount, gross_sales),
        cancellation_invoice_rate=_safe_ratio(cancellation_orders, commercial_orders),
        known_customer_sales_coverage=_safe_ratio(known_customer_sales, gross_sales),
        countries=int(pd.concat([sales["country"], cancellations["country"]]).nunique()),
        products=int(
            pd.concat([sales["stock_code"], cancellations["stock_code"]]).nunique()
        ),
    )


def monthly_kpis(data: pd.DataFrame) -> pd.DataFrame:
    commercial = data.loc[
        data["is_valid_line"]
        & data["analysis_status"].isin(["sale", "cancellation"])
    ].copy()
    grouped = commercial.groupby("month", observed=True).agg(
        gross_sales=("gross_sales_amount", "sum"),
        cancellation_amount=("cancellation_amount", "sum"),
        net_sales=("net_sales_amount", "sum"),
    )
    grouped["completed_orders"] = (
        commercial.loc[commercial["analysis_status"].eq("sale")]
        .groupby("month", observed=True)["invoice_no"]
        .nunique()
    )
    grouped["cancellation_orders"] = (
        commercial.loc[commercial["analysis_status"].eq("cancellation")]
        .groupby("month", observed=True)["invoice_no"]
        .nunique()
    )
    grouped["active_customers"] = (
        commercial.loc[
            commercial["analysis_status"].eq("sale")
            & commercial["customer_id"].notna()
        ]
        .groupby("month", observed=True)["customer_id"]
        .nunique()
    )
    grouped = grouped.fillna(0).reset_index().sort_values("month")
    grouped["average_order_value"] = grouped["gross_sales"].div(
        grouped["completed_orders"].replace(0, np.nan)
    ).fillna(0)
    grouped["cancellation_value_rate"] = grouped["cancellation_amount"].div(
        grouped["gross_sales"].replace(0, np.nan)
    ).fillna(0)
    return grouped


def country_performance(data: pd.DataFrame) -> pd.DataFrame:
    commercial = data.loc[
        data["is_valid_line"]
        & data["analysis_status"].isin(["sale", "cancellation"])
    ].copy()
    result = commercial.groupby("country", observed=True).agg(
        gross_sales=("gross_sales_amount", "sum"),
        cancellation_amount=("cancellation_amount", "sum"),
        net_sales=("net_sales_amount", "sum"),
    )
    sales = commercial.loc[commercial["analysis_status"].eq("sale")]
    result["completed_orders"] = sales.groupby("country", observed=True)["invoice_no"].nunique()
    result["active_customers"] = (
        sales.loc[sales["customer_id"].notna()]
        .groupby("country", observed=True)["customer_id"]
        .nunique()
    )
    result = result.fillna(0).reset_index().sort_values("net_sales", ascending=False)
    result["sales_share"] = result["gross_sales"].div(result["gross_sales"].sum())
    result["cumulative_sales_share"] = result["sales_share"].cumsum()
    result["average_order_value"] = result["gross_sales"].div(
        result["completed_orders"].replace(0, np.nan)
    ).fillna(0)
    result["cancellation_value_rate"] = result["cancellation_amount"].div(
        result["gross_sales"].replace(0, np.nan)
    ).fillna(0)
    return result


def product_performance(data: pd.DataFrame) -> pd.DataFrame:
    commercial = data.loc[
        data["is_valid_line"]
        & data["analysis_status"].isin(["sale", "cancellation"])
    ].copy()
    latest_description = (
        commercial.loc[commercial["description"].notna()]
        .sort_values("invoice_date")
        .drop_duplicates("stock_code", keep="last")
        .set_index("stock_code")["description"]
    )
    result = commercial.groupby("stock_code", observed=True).agg(
        gross_sales=("gross_sales_amount", "sum"),
        cancellation_amount=("cancellation_amount", "sum"),
        net_sales=("net_sales_amount", "sum"),
        net_units=("commercial_units", "sum"),
    )
    sales = commercial.loc[commercial["analysis_status"].eq("sale")]
    result["completed_orders"] = sales.groupby("stock_code", observed=True)["invoice_no"].nunique()
    result["description"] = latest_description
    result = result.fillna({"completed_orders": 0, "description": "Description unavailable"})
    result = result.reset_index().sort_values("net_sales", ascending=False)
    result["sales_share"] = result["gross_sales"].div(result["gross_sales"].sum())
    result["cancellation_value_rate"] = result["cancellation_amount"].div(
        result["gross_sales"].replace(0, np.nan)
    ).fillna(0)
    return result


def customer_performance(data: pd.DataFrame) -> pd.DataFrame:
    known = data.loc[
        data["is_valid_line"]
        & data["analysis_status"].isin(["sale", "cancellation"])
        & data["customer_id"].notna()
    ].copy()
    sales = known.loc[known["analysis_status"].eq("sale")]
    last_date = sales["invoice_date"].max()
    result = known.groupby("customer_id", observed=True).agg(
        gross_sales=("gross_sales_amount", "sum"),
        cancellation_amount=("cancellation_amount", "sum"),
        net_sales=("net_sales_amount", "sum"),
    )
    sales_agg = sales.groupby("customer_id", observed=True).agg(
        completed_orders=("invoice_no", "nunique"),
        last_purchase=("invoice_date", "max"),
        first_purchase=("invoice_date", "min"),
    )
    result = result.join(sales_agg, how="left").fillna({"completed_orders": 0})
    result["recency_days"] = (last_date - result["last_purchase"]).dt.days
    result["average_order_value"] = result["gross_sales"].div(
        result["completed_orders"].replace(0, np.nan)
    ).fillna(0)

    eligible = result["completed_orders"].gt(0) & result["recency_days"].notna()
    ranked = result.loc[eligible]
    if len(ranked) >= 5:
        result.loc[eligible, "recency_score"] = pd.qcut(
            ranked["recency_days"].rank(method="first", ascending=False), 5, labels=False
        ) + 1
        result.loc[eligible, "frequency_score"] = pd.qcut(
            ranked["completed_orders"].rank(method="first"), 5, labels=False
        ) + 1
        result.loc[eligible, "monetary_score"] = pd.qcut(
            ranked["net_sales"].rank(method="first"), 5, labels=False
        ) + 1
    else:
        result[["recency_score", "frequency_score", "monetary_score"]] = 0

    def segment(row: pd.Series) -> str:
        if row.get("completed_orders", 0) <= 0:
            return "No completed order"
        r = float(row.get("recency_score", 0) or 0)
        f = float(row.get("frequency_score", 0) or 0)
        m = float(row.get("monetary_score", 0) or 0)
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        if f >= 4 and m >= 3:
            return "Loyal"
        if r <= 2 and (f >= 3 or m >= 3):
            return "At risk"
        if r >= 4 and f <= 2:
            return "New / promising"
        return "Core"

    result["segment"] = result.apply(segment, axis=1)
    return result.reset_index().sort_values("net_sales", ascending=False)


def public_customer_view(customers: pd.DataFrame) -> pd.DataFrame:
    """Replace source customer IDs with repository-safe analytical references."""
    public = customers.copy()
    identifiers = sorted(int(value) for value in public["customer_id"].dropna().unique())
    references = {
        customer_id: f"CUST-{index:04d}"
        for index, customer_id in enumerate(identifiers, start=1)
    }
    public.insert(0, "customer_ref", public["customer_id"].map(references))
    return public.drop(columns=["customer_id"])


def cancellation_analysis(data: pd.DataFrame) -> pd.DataFrame:
    cancellations = data.loc[
        data["is_valid_line"] & data["analysis_status"].eq("cancellation")
    ].copy()
    return (
        cancellations.groupby(["month", "country"], observed=True)
        .agg(
            cancellation_amount=("cancellation_amount", "sum"),
            cancellation_orders=("invoice_no", "nunique"),
            cancellation_lines=("invoice_no", "size"),
        )
        .reset_index()
        .sort_values("cancellation_amount", ascending=False)
    )
