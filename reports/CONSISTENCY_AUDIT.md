# Consistency Audit

**Overall result: PASS — 12/12 automated checks passed.**

This report tests internal and cross-artifact consistency. It does not claim that historical observations are universally causal or representative of a current retailer.

| Check | Status | Evidence |
|---|---|---|
| Source and validity row counts | Pass | 1,067,371 source; 1,067,366 valid; 5 invalid |
| UCI C-prefix cancellation rule | Pass | 19,494 cancellation lines; every cancellation invoice begins C |
| Non-C negative lines separated as adjustments | Pass | 3,457 lines across 3,393 invoices |
| Cancellation invoice KPI denominator | Pass | 8,292 / 50,230 = 16.5081% |
| Line-level monetary controls | Pass | £20,972,594.57 − £1,527,415.00 = £19,445,179.57 |
| Adjustment value isolated from commercial KPIs | Pass | Recorded adjustment value: £0.00 |
| SQLite fact model reconciliation | Pass | 1,067,366 fact rows; 0 status-rule violations; monetary totals match |
| Monthly report reconciliation | Pass | Gross, cancellation and net columns reconcile to executive totals |
| Country report reconciliation | Pass | Gross, cancellation and net columns reconcile to executive totals |
| Stock-code report reconciliation | Pass | Gross, cancellation and net columns reconcile to executive totals |
| Public customer reference protection | Pass | 5,942 unique CUST-#### references; source customer ID absent |
| Excel control totals | Pass | Workbook values match metrics.json; stock-code terminology is explicit |

## Governed interpretation

- UCI defines an invoice beginning with `C` as a cancellation; only those valid invoice lines feed cancellation KPIs.
- Valid negative-quantity lines without `C` are retained as stock adjustments and excluded from cancellation invoice/value metrics.
- Stock-code rankings retain postage/service/charge codes because no authoritative merchandise taxonomy is available.
- Net sales is gross sales less recorded cancellation amount; it is not profit, recognised revenue or causal impact.
