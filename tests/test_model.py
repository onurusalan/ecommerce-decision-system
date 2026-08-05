from __future__ import annotations

import unittest

from ecommerce_analytics.model import build_star_schema
from ecommerce_analytics.transform import clean_transactions
from test_metrics import fixture


class StarSchemaTests(unittest.TestCase):
    def test_fact_keys_resolve_to_dimensions(self) -> None:
        tables = build_star_schema(clean_transactions(fixture()))
        fact = tables["fact_transactions"]
        self.assertTrue(set(fact["date_key"]).issubset(set(tables["dim_date"]["date_key"])))
        self.assertTrue(set(fact["product_key"]).issubset(set(tables["dim_product"]["product_key"])))
        self.assertTrue(set(fact["customer_key"]).issubset(set(tables["dim_customer"]["customer_key"])))
        self.assertTrue(set(fact["country_key"]).issubset(set(tables["dim_country"]["country_key"])))

    def test_unknown_customer_uses_zero_key(self) -> None:
        tables = build_star_schema(clean_transactions(fixture()))
        self.assertIn(0, set(tables["dim_customer"]["customer_key"]))
        self.assertIn(0, set(tables["fact_transactions"]["customer_key"]))


if __name__ == "__main__":
    unittest.main()
