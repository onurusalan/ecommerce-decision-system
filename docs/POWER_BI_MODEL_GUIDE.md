# Power BI Model & Measure Guide

The repository already provides the semantic model as compressed CSV tables and SQLite. For a Power BI version, import the five schema tables from `data/processed/`.

## Relationships

| From | To | Cardinality | Filter direction |
|---|---|---|---|
| `dim_date[date_key]` | `fact_transactions[date_key]` | 1:* | Single |
| `dim_product[product_key]` | `fact_transactions[product_key]` | 1:* | Single |
| `dim_customer[customer_key]` | `fact_transactions[customer_key]` | 1:* | Single |
| `dim_country[country_key]` | `fact_transactions[country_key]` | 1:* | Single |

Mark `dim_date[calendar_date]` as the date table. Hide surrogate keys from report users.

## Core DAX measures

```DAX
Gross Sales =
SUM ( fact_transactions[gross_sales_amount] )

Cancellation Amount =
SUM ( fact_transactions[cancellation_amount] )

Stock Adjustment Amount =
SUM ( fact_transactions[adjustment_amount] )

Net Sales =
[Gross Sales] - [Cancellation Amount]

Completed Orders =
CALCULATE (
    DISTINCTCOUNT ( fact_transactions[invoice_no] ),
    fact_transactions[analysis_status] = "sale"
)

Cancellation Orders =
CALCULATE (
    DISTINCTCOUNT ( fact_transactions[invoice_no] ),
    fact_transactions[analysis_status] = "cancellation"
)

Commercial Invoices =
CALCULATE (
    DISTINCTCOUNT ( fact_transactions[invoice_no] ),
    fact_transactions[analysis_status] IN { "sale", "cancellation" }
)

Cancellation Invoice Rate =
DIVIDE ( [Cancellation Orders], [Commercial Invoices] )

Stock Adjustment Invoices =
CALCULATE (
    DISTINCTCOUNT ( fact_transactions[invoice_no] ),
    fact_transactions[analysis_status] = "adjustment"
)

Average Order Value =
DIVIDE ( [Gross Sales], [Completed Orders] )

Cancellation Value Rate =
DIVIDE ( [Cancellation Amount], [Gross Sales] )

Active Identified Customers =
CALCULATE (
    DISTINCTCOUNT ( fact_transactions[customer_key] ),
    fact_transactions[analysis_status] = "sale",
    fact_transactions[customer_key] <> 0
)

Net Sales Previous Month =
CALCULATE ( [Net Sales], DATEADD ( dim_date[calendar_date], -1, MONTH ) )

Net Sales MoM % =
DIVIDE ( [Net Sales] - [Net Sales Previous Month], [Net Sales Previous Month] )
```

## Recommended report pages

1. **Executive overview:** KPI cards, monthly net-sales trend, cancellation-value rate and decision annotation.
2. **Markets and stock codes:** ranked bars, concentration/Pareto and a cancellation watchlist. Retain service/charge codes unless a governed merchandise taxonomy is added.
3. **Customer value:** RFM segment distribution, top customers and known-ID coverage.
4. **Data quality:** issue counts, lineage explanation and refresh metadata.

Use date, country and stock code as slicers. Avoid bi-directional relationships and avoid naming `[Net Sales]` as profit.
