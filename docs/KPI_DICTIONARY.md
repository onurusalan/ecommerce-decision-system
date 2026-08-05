# KPI Dictionary

All monetary calculations use source `Quantity × Price` and are shown in **GBP (£)**. The dataset contains no cost field; therefore none of the following metrics is profit.

| KPI | Business definition | Formula | Grain / window | Inclusions | Exclusions / caveat |
|---|---|---|---|---|---|
| Source rows | Rows read from both workbook sheets | `COUNT(source rows)` | Full source | Every loaded row | None |
| Valid lines | Lines meeting required transaction rules | `COUNT(is_valid_line = true)` | Transaction line | Invoice, stock, date, country, non-zero quantity, non-negative price | Negative price or missing required fields |
| Gross sales | Positive value recorded on valid sale lines | `SUM(quantity × unit_price)` where status = sale | Selected context | Positive quantity, valid non-cancellation invoice; zero-price line contributes zero | Cancellation and invalid lines; not collected cash |
| Cancellation amount | Absolute value of valid cancellation lines | `SUM(ABS(quantity × unit_price))` where status = cancellation | Selected context | Valid invoice beginning `C`, following the UCI data card | No cancellation reason; not necessarily product return |
| Net sales | Sales value after recorded cancellation value | `gross sales − cancellation amount` | Selected context | Same lines as above | **Not profit**, margin or recognised revenue |
| Completed orders | Distinct invoices containing a valid sale line | `COUNT DISTINCT(invoice_no)` where status = sale | Selected context | Zero-price sale invoice is included | Invoice may not equal fulfilled/paid order because status is absent |
| Cancellation orders | Distinct invoices containing an official cancellation line | `COUNT DISTINCT(invoice_no)` where status = cancellation | Selected context | Valid invoice beginning `C` | An invoice record does not reveal cancellation reason or outcome |
| Stock-adjustment invoices | Distinct non-`C` invoices containing a negative-quantity line | `COUNT DISTINCT(invoice_no)` where status = adjustment | Selected context | Valid negative quantity without `C` prefix | Operational classification; not treated as a customer cancellation |
| Average order value | Mean gross sales per completed invoice | `gross sales / completed orders` | Selected context | Valid sale lines | Gross, not net, order value |
| Cancellation value rate | Recorded cancelled value relative to gross sale value | `cancellation amount / gross sales` | Selected context | Valid sale/cancellation values | Undefined at zero gross sales; shown as zero in exported tables |
| Cancellation invoice rate | Share of commercial invoice IDs carrying the official cancellation signal | `cancellation orders / distinct sale-or-cancellation invoices` | Selected context | Valid sale and `C`-prefix invoices | Excludes adjustment-only invoice IDs; not a customer return rate |
| Active identified customers | Known customer IDs with at least one completed order | `COUNT DISTINCT(customer_id)` on sale lines | Selected context | Non-null customer ID | Missing IDs excluded |
| Repeat customer rate | Share of active identified customers with 2+ completed invoices | `customers with >=2 orders / active customers` | Full observed period unless filtered | Known customer IDs | Sensitive to observation window; not retention rate |
| Known-customer sales coverage | Gross sales linked to known customers | `known-customer gross sales / gross sales` | Selected context | Valid sale lines | Measures ID coverage, not customer quality |
| Country sales share | Market contribution to gross sales | `country gross sales / all-country gross sales` | Selected context | Valid sale lines | No currency/geographic normalization |
| Product cancellation value rate | Cancelled product value relative to product gross sales | `product cancellation / product gross sales` | Product + selected period | Valid product lines | Use minimum-value threshold before ranking to avoid tiny denominators |
| RFM segment | Rule-based decision label from recency, frequency and monetary quintiles | Quintile scores over known customers | Full observed period | Customers with completed order | Heuristic prioritisation, not predictive risk |

## Transaction classification rules

1. A required field failure or negative price sets `analysis_status = invalid`; the row stays in the clean file but is excluded from KPIs.
2. A valid invoice beginning with `C` is a cancellation, following UCI documentation.
3. A valid non-`C` negative-quantity line is a stock adjustment, not a customer cancellation. All 3,457 such source lines have zero price, so their recorded adjustment value is £0.
4. A remaining valid non-`C`, positive-quantity line is a sale.
5. Candidate duplicates are flagged but retained because the source provides no unique line identifier and repeated SKU lines can be legitimate.

## Partial-period rule

December 2011 contains only nine days. It is included in totals, labelled as partial in interpretation, and must not be compared with complete months as if coverage were equal.
