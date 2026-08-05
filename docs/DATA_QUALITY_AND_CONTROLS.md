# Data Quality & Control Log

## Measured baseline

| Control | Result | Decision |
|---|---:|---|
| Source rows loaded | 1,067,371 | Pass |
| Valid analytical lines | 1,067,366 | Pass |
| Invalid lines | 5 | Excluded; all have negative unit price |
| Missing customer ID | 243,007 (22.77%) | Retain in sales; exclude from customer KPIs |
| Missing description | 4,382 (0.41%) | Retain; use unavailable label in product dimension |
| Zero unit price | 6,202 (0.58%) | Retain as zero-value operational lines |
| Cancellation-signal mismatch | 3,458 (0.32%) | `C` prefix governs cancellation; 3,457 non-`C` negative lines become stock adjustments and one positive `C` line remains cancellation |
| Non-`C` negative stock adjustments | 3,457 lines / 3,393 invoices | Separated from cancellation KPIs; every line has zero recorded unit price |
| Duplicate-candidate rows | 67,242 (6.30%) | Flag, do not delete without a unique line ID |
| Date / product / customer / country orphans | 0 / 0 / 0 / 0 | Pass |
| Net-sales identity delta | £0.00 | Pass |

The machine-readable table is rebuilt as `reports/data_quality_summary.csv`.

Source customer IDs remain available only in ignored local analytical files. Public customer CSV and workbook outputs use generated `CUST-####` references without publishing the source-ID mapping.

## Why duplicate candidates are not removed

The source has invoice and product identifiers but no unique invoice-line key. Two identical rows can represent a genuine repeated order line. Automatic deletion could understate sales. The pipeline therefore records provenance, flags candidates and leaves removal for a source-owner-approved rule.

## Quality gates enforced in code

- At least one row must load.
- At least 99% of invoice dates must parse.
- At least 99% of invoice numbers must be present.
- Sale, cancellation and stock-adjustment records must all exist.
- Unit tests assert KPI formulas and unknown-customer key behaviour.
- SQL checks assert zero orphan dimension keys and the net-sales accounting identity.

## Reconciliation procedure

1. Compare `reports/metrics.json` to the executive KPI workbook values.
2. Run `sql/quality_checks.sql` against SQLite.
3. Run the first query in `sql/analysis_queries.sql` and compare gross, cancellation and net totals.
4. Confirm exported country and product totals sum to the same fact totals within £0.01.
