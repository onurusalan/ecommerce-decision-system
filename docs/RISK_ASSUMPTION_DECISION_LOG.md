# Risk, Assumption & Decision Log

## Risks

| ID | Risk | Likelihood | Impact | Mitigation | Residual status |
|---|---|---:|---:|---|---|
| R-01 | Net sales is misrepresented as profit | Medium | High | Rename scope; repeat “not profit” in README, KPI dictionary and artifacts | Controlled |
| R-02 | Missing customer IDs bias customer conclusions | High | Medium | Report 84.6% value coverage; scope customer KPIs to known IDs | Visible |
| R-03 | Duplicate candidates are deleted incorrectly | Medium | High | Flag only; require source-approved line key before deletion | Controlled |
| R-04 | Partial December 2011 creates false trend conclusion | High | Medium | Label as partial; prohibit full-month comparison | Visible |
| R-05 | Cancellation is interpreted as a known operational cause | Medium | High | Use exposure language; request reason codes for root cause | Controlled |
| R-06 | Historical UK retailer data is treated as current/representative | Medium | High | Describe scope and date; avoid generalising beyond source | Visible |
| R-07 | Customer IDs are used for re-identification | Low | High | Keep the source model local; export only generated `CUST-####` references; prohibit enrichment | Controlled |

## Assumptions

| ID | Assumption | Validation / consequence |
|---|---|---|
| A-01 | Monetary values are interpreted as GBP based on retailer context | No currency field exists; document explicitly |
| A-02 | Invoice `C` prefix is the authoritative cancellation indicator | Defined by UCI data card |
| A-03 | Positive, valid non-cancellation lines represent sale value | Does not guarantee payment or fulfilment |
| A-04 | Customer ID is stable across the observation period | Required for repeat/RFM analysis; cannot be independently verified |
| A-05 | Latest non-null product description is suitable for display | Stock code remains the analytical key |
| A-06 | Non-`C` negative-quantity lines represent stock adjustments, not customer cancellations | Prevents 3,393 adjustment-only invoices from inflating the cancellation invoice KPI |

## Key decisions

| ID | Decision | Rationale | Date |
|---|---|---|---|
| D-01 | Rename project from profitability to sales/cancellations/customer value | No cost or margin field is available | 2026-08-05 |
| D-02 | Select UCI real transaction data over a small synthetic alternative | Better provenance, scale and licence clarity | 2026-08-05 |
| D-03 | Retain duplicate candidates | Source lacks a unique line identifier | 2026-08-05 |
| D-04 | Keep missing customer lines in sales totals | Customer absence does not invalidate transaction value | 2026-08-05 |
| D-05 | Use SQLite star schema as portable semantic layer | Demonstrates SQL and supports reproducible review | 2026-08-05 |
| D-06 | Use RFM as a transparent heuristic, not a predictive model | No labelled churn/outcome variable exists | 2026-08-05 |
| D-07 | Separate non-`C` negative lines from official cancellations | UCI defines `C` prefix as the cancellation signal; the affected lines have £0 recorded value | 2026-08-06 |
