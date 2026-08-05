# Requirements Traceability Matrix

| Requirement | Design / implementation | Output evidence | Test | Status |
|---|---|---|---|---|
| BR-01 Governed KPI definitions | `analytics.py`, KPI dictionary | `metrics.json`, workbook KPI sheet | UAT-01, UAT-05 | Verified |
| BR-02 Month/country/product comparison | Aggregation functions + SQL | Monthly, country, product CSVs | UAT-02, UAT-03 | Verified |
| BR-03 Known vs unknown customer | Null-aware customer rules; key 0 | Customer report, customer dimension | UAT-04; unit model test | Verified |
| BR-04 Cancellation visibility | Status classification and measures | Dashboard, cancellation report | UAT-05 | Verified |
| BR-05 Row-level provenance | `source_sheet`, `source_row` | Fact table | UAT-06 | Verified |
| BR-06 Quality transparency | Quality report and gates | Quality CSV and control doc | UAT-07, UAT-08 | Verified |
| BR-07 SQL access | SQLite writer, schema, indexes, views | SQLite DB + three SQL files | UAT-07 | Verified |
| BR-08 Executive usability | Editorial dashboard/workbook/deck design | PNG, HTML, XLSX, PPTX | UAT-10, UAT-11 | Verified |
| FR-01 Multi-sheet ingestion | `ingest.py` aliases and provenance | Clean transaction file | UAT-06 | Verified |
| FR-02 Classification | `transform.py` | Quality report and fact status | Unit metric test | Verified |
| FR-03 KPI export | `analytics.py`, `reporting.py` | JSON/CSV/XLSX | UAT-01 | Verified |
| FR-04 Breakdown exports | Aggregation modules | Five analysis tables | UAT-02, UAT-03 | Verified |
| FR-05 Star schema | `model.py`, `schema.sql` | Dimensions, fact and SQLite | UAT-07 | Verified |
| FR-06 Dashboard | `visuals.py` | PNG and HTML | UAT-10 | Verified |
| FR-07 Office artifacts | Artifact-tool builders | XLSX and PPTX | UAT-11 | Verified |
| FR-08 Automated tests | `tests/`, `quality_checks.sql` | Test logs | UAT-07, UAT-08 | Verified |
