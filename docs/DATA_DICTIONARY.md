# Data Dictionary

## Source fields

| Canonical field | Source label(s) | Type | Meaning | Null handling | Sensitivity |
|---|---|---|---|---|---|
| `invoice_no` | Invoice | string | Transaction identifier; UCI states a `C` prefix indicates cancellation | Missing → invalid | Internal identifier |
| `stock_code` | StockCode | string | Product/item code | Missing → invalid product analysis | Internal identifier |
| `description` | Description | string | Item description | Retained as unavailable | Public product text |
| `quantity` | Quantity | decimal | Item units recorded on the line | Missing/zero → invalid | Non-sensitive |
| `invoice_date` | InvoiceDate | datetime | Transaction timestamp | Unparseable → invalid | Non-sensitive |
| `unit_price` | Price | decimal GBP | Unit price recorded by source | Missing/negative → invalid; zero retained | Commercial |
| `customer_id` | Customer ID | nullable integer | Pseudonymous customer identifier | Missing retained in sales; excluded from customer KPIs | Pseudonymous |
| `country` | Country | string | Country recorded on transaction | Missing → invalid country analysis | Broad geography |

## Derived transaction fields

| Field | Type | Derivation / role |
|---|---|---|
| `source_sheet` | string | Original workbook sheet |
| `source_row` | integer | Excel row number including header offset |
| `invoice_cancel_flag` | boolean | Invoice begins with `C` |
| `negative_quantity_flag` | boolean | Quantity < 0 |
| `duplicate_candidate_flag` | boolean | Full business-field duplicate; informational only |
| `is_valid_line` | boolean | Required-field and numeric business rules pass |
| `analysis_status` | category | `sale`, `cancellation`, `adjustment`, `invalid` or review fallback |
| `gross_sales_amount` | decimal GBP | Positive sale-line amount; otherwise 0 |
| `cancellation_amount` | decimal GBP | Absolute cancellation-line amount; otherwise 0 |
| `adjustment_amount` | decimal GBP | Absolute non-`C` negative-line amount; otherwise 0 |
| `net_sales_amount` | decimal GBP | Gross sales amount − cancellation amount |
| `commercial_units` | decimal | Quantity for sale/cancellation lines; adjustment lines contribute 0 |
| `invoice_date_only` | date | Normalised calendar date |
| `month` | string | `YYYY-MM` reporting period |
| `customer_known_flag` | boolean | Customer ID present |
| `customer_ref` | string | Repository-safe `CUST-####` reference used only in public report/workbook outputs; the source customer ID is not exported there |

## Star schema

Fact grain is **one valid source transaction line**.

| Table | Key | Role |
|---|---|---|
| `fact_transactions` | `transaction_line_key` | Invoice line measures, status and source lineage |
| `dim_date` | `date_key` (`YYYYMMDD`) | Calendar attributes for time filtering |
| `dim_product` | `product_key` | Stock code and latest non-null description |
| `dim_customer` | `customer_key` | Customer ID; key 0 represents unknown |
| `dim_country` | `country_key` | Country label |

The logical DDL is in `sql/schema.sql`; the materialised database is `data/processed/ecommerce_analytics.sqlite`. Processed model files are Git-ignored. Public customer report/workbook outputs replace source customer IDs with `customer_ref` values.
