from __future__ import annotations

import unittest

import pandas as pd

from ecommerce_analytics.analytics import calculate_metrics, public_customer_view
from ecommerce_analytics.transform import clean_transactions


def fixture() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "invoice_no": ["A", "A", "B", "C1", "D", "E"],
            "stock_code": ["P1", "P2", "P1", "P1", "P3", "P4"],
            "description": ["One", "Two", "One", "One", "Three", "Free"],
            "quantity": [2, 1, 3, -1, 1, 1],
            "invoice_date": pd.to_datetime(
                ["2020-01-01", "2020-01-01", "2020-02-01", "2020-02-02", "2020-03-01", "2020-03-02"]
            ),
            "unit_price": [10, 5, 10, 10, 20, 0],
            "customer_id": [1, 1, 1, 1, 2, pd.NA],
            "country": ["UK"] * 6,
            "source_sheet": ["fixture"] * 6,
            "source_row": range(2, 8),
        }
    )


class MetricTests(unittest.TestCase):
    def test_executive_metrics_follow_dictionary(self) -> None:
        metrics = calculate_metrics(clean_transactions(fixture()))
        self.assertEqual(metrics.source_rows, 6)
        self.assertAlmostEqual(metrics.gross_sales, 75.0)
        self.assertAlmostEqual(metrics.cancellation_amount, 10.0)
        self.assertAlmostEqual(metrics.net_sales, 65.0)
        self.assertEqual(metrics.completed_orders, 4)
        self.assertEqual(metrics.cancellation_orders, 1)
        self.assertEqual(metrics.stock_adjustment_lines, 0)
        self.assertAlmostEqual(metrics.average_order_value, 18.75)
        self.assertEqual(metrics.active_customers, 2)
        self.assertAlmostEqual(metrics.repeat_customer_rate, 0.5)
        self.assertAlmostEqual(metrics.cancellation_value_rate, 10 / 75)
        self.assertAlmostEqual(metrics.cancellation_invoice_rate, 1 / 5)

    def test_positive_quantity_on_c_invoice_is_conservative_cancellation(self) -> None:
        row = fixture().iloc[[0]].copy()
        row["invoice_no"] = "C999"
        row["quantity"] = 1
        clean = clean_transactions(row)
        self.assertEqual(clean.iloc[0]["analysis_status"], "cancellation")
        self.assertAlmostEqual(float(clean.iloc[0]["net_sales_amount"]), -10.0)

    def test_negative_non_c_line_is_adjustment_not_cancellation(self) -> None:
        row = fixture().iloc[[0]].copy()
        row["invoice_no"] = "ADJ999"
        row["quantity"] = -2
        clean = clean_transactions(row)
        metrics = calculate_metrics(clean)
        self.assertEqual(clean.iloc[0]["analysis_status"], "adjustment")
        self.assertAlmostEqual(float(clean.iloc[0]["adjustment_amount"]), 20.0)
        self.assertAlmostEqual(float(clean.iloc[0]["cancellation_amount"]), 0.0)
        self.assertEqual(metrics.cancellation_orders, 0)
        self.assertEqual(metrics.stock_adjustment_invoices, 1)

    def test_public_customer_view_removes_source_ids(self) -> None:
        customers = pd.DataFrame({"customer_id": [17850, 12346], "net_sales": [10.0, 20.0]})
        public = public_customer_view(customers)
        self.assertNotIn("customer_id", public.columns)
        self.assertEqual(public["customer_ref"].tolist(), ["CUST-0002", "CUST-0001"])


if __name__ == "__main__":
    unittest.main()
