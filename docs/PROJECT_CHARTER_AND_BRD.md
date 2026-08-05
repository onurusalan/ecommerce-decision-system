# Project Charter & Business Requirements Document

## Document control

| Field | Value |
|---|---|
| Project | E-Commerce Sales, Cancellations & Customer Value Decision System |
| Owner | Onur Usalan |
| Version | 1.0 |
| Status | Portfolio case — completed analytical build |
| Data classification | Public dataset; pseudonymous customer identifiers |
| Decision cadence | Proposed monthly management review |

## 1. Business problem

Commercial and operational teams need a shared view of sales value, cancellations, customer behaviour and concentration risk. When calculations are built ad hoc, teams can use different denominators, confuse net sales with profit and prioritise actions without an auditable link to evidence.

## 2. Decision statement

Determine which **periods, markets, products and customer groups** deserve the first management intervention to protect sales value, investigate cancellation exposure and improve customer retention.

## 3. Objectives and success measures

1. Establish a reconciled baseline for gross sales, cancellation amount, net sales, orders and customer repeat behaviour.
2. Provide drill-down tables for month, country, product and customer.
3. Make KPI definitions, exclusions and limitations visible beside results.
4. Trace each business requirement to an implementation component and acceptance test.
5. Rebuild the analytical output from the official source with one command.

Success means all mandatory requirements pass UAT, SQLite foreign-key checks return zero orphans and the net-sales control identity returns zero difference.

## 4. Scope

### In scope

- UCI Online Retail II workbook, both source sheets
- Data profiling, type standardisation and row-level provenance
- Sale/cancellation/stock-adjustment classification and data-quality exceptions
- Descriptive trend, market, product and customer analysis
- RFM-based decision segmentation for known customers
- SQLite star schema, SQL queries, dashboard, workbook and executive deck
- Business requirements, KPI/data dictionaries, process, UAT and RTM

### Out of scope

- Profit, gross margin or unit economics because COGS is absent
- Causal claims about promotions, prices or cancellation drivers
- Live-system integration, production scheduling or automated customer decisions
- Currency conversion; the source retailer's values are treated as GBP in line with dataset context
- Direct contact with the original retailer or validation by its employees

## 5. Stakeholders and needs

| Stakeholder | Decision need | Primary view |
|---|---|---|
| Executive sponsor | Where to focus management attention | Executive dashboard and deck |
| Commercial lead | Which markets/products drive or dilute sales value | Country and product analysis |
| Operations lead | Where cancellation exposure needs investigation | Cancellation watchlist |
| Customer/CRM lead | Which customers need retention attention | RFM segment and customer table |
| Data owner | Whether the figures are complete and reproducible | Quality log, lineage and controls |
| Business Analyst | Whether evidence, requirements and tests remain traceable | BRD, KPI dictionary, RTM and UAT |

## 6. Business requirements

| ID | Requirement | Priority | Acceptance summary |
|---|---|---:|---|
| BR-01 | One governed definition must exist for each executive KPI. | Must | KPI dictionary includes formula, grain, inclusions, exclusions and caveat. |
| BR-02 | Management must compare performance by month, country and product. | Must | Report tables reconcile to the same fact control total. |
| BR-03 | Customer analysis must separate known from missing customer IDs. | Must | Missing IDs remain in sales totals and are absent from customer metrics. |
| BR-04 | Cancellation exposure must be visible as both value and invoice measures. | Must | Dashboard/workbook expose amount, value rate and cancellation orders. |
| BR-05 | Every fact row must retain source-sheet and source-row provenance. | Must | Fact model contains populated lineage fields. |
| BR-06 | Data-quality decisions must be visible and reproducible. | Must | Measured issue counts and treatments are exported on every run. |
| BR-07 | A reviewer must be able to query the final analytical model with SQL. | Should | SQLite database, schema and business queries are supplied. |
| BR-08 | Results must be suitable for non-technical decision makers. | Should | Executive workbook, dashboard and 10-slide deck use plain-language labels. |

## 7. Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | Ingest all workbook sheets and map schema aliases to canonical fields. |
| FR-02 | Classify valid rows as sale, UCI-defined cancellation or non-commercial stock adjustment using documented rules. |
| FR-03 | Calculate executive KPIs and export them as JSON/CSV and workbook values. |
| FR-04 | Produce month, country, product, customer and cancellation breakdowns. |
| FR-05 | Materialise a transaction-line star schema in compressed CSV and SQLite. |
| FR-06 | Generate a static dashboard image and self-contained HTML report. |
| FR-07 | Provide formula-backed Excel summaries and a sourced management deck. |
| FR-08 | Run deterministic unit tests and SQL control checks. |

## 8. Non-functional requirements

| ID | Requirement | Target |
|---|---|---|
| NFR-01 | Reproducibility | One command from a clean environment after prerequisites |
| NFR-02 | Accuracy | KPI totals reconcile to fact table within £0.01 |
| NFR-03 | Traceability | 100% of Must requirements mapped to UAT |
| NFR-04 | Performance | Full analytical pipeline completes within 5 minutes on the reference laptop |
| NFR-05 | Accessibility | Colour is not the sole carrier of meaning; labels and units are explicit |
| NFR-06 | Privacy | No attempt to re-identify pseudonymous customers |
| NFR-07 | Portability | SQLite, CSV, XLSX, PPTX, PNG and HTML outputs use open/common formats |

## 9. RACI

| Activity | Sponsor | Commercial | Operations | Data owner | Business Analyst |
|---|---:|---:|---:|---:|---:|
| Approve decision question | A | C | C | I | R |
| Approve KPI definitions | A | R | C | C | R |
| Validate source and quality rules | I | C | C | A/R | R |
| Build analysis and artifacts | I | C | C | C | A/R |
| Approve operational action | A | C | R | I | C |
| Monitor outcome | A | R | R | C | C |

`R` Responsible · `A` Accountable · `C` Consulted · `I` Informed. Roles are a proposed operating model for this portfolio scenario.

## 10. Approval note

This document demonstrates BA structure for a public-data portfolio case. It has not been approved by, and must not be presented as work for, the retailer represented in the source dataset.
