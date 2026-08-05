# User Stories & Acceptance Criteria

## US-01 — Executive decision view

**As an executive sponsor, I want a concise view of sales value, orders and cancellation exposure so that I can select the first area for management attention.**

- **Given** the full validated source is loaded, **when** the executive view opens, **then** gross sales, cancellation amount, net sales, completed orders, AOV and cancellation value rate use the governed KPI definitions.
- **Given** a KPI is shown, **when** a reviewer reads its note, **then** net sales is explicitly distinguished from profit.
- **Given** the 2011-12 period is shown, **when** it is interpreted, **then** the partial-month limitation is visible in documentation.

## US-02 — Commercial market/product analysis

**As a commercial lead, I want ranked country and product views so that I can distinguish scale, concentration and cancellation exposure.**

- **Given** the country table, **when** shares are summed, **then** gross-sales share equals 100% within rounding tolerance.
- **Given** a product is ranked for cancellation, **when** its rate is reviewed, **then** gross sales and cancellation amount are also present.
- **Given** a product description is missing, **when** the row is displayed, **then** the stock code remains usable and description is labelled unavailable.

## US-03 — Operations cancellation watchlist

**As an operations lead, I want cancellation value by month, country and product so that I can choose samples for root-cause investigation.**

- **Given** an invoice begins with `C`, **when** it is classified, **then** its valid value is included in cancellation amount.
- **Given** cancellation reason is absent, **when** an insight is written, **then** it does not claim a cause.
- **Given** a negative non-`C` quantity, **when** the pipeline runs, **then** it is flagged as a signal mismatch and treated consistently.

## US-04 — Customer prioritisation

**As a CRM lead, I want a transparent customer-value segment so that I can design a controlled retention test.**

- **Given** a customer ID is missing, **when** sales totals are calculated, **then** its sale value remains included.
- **Given** a customer ID is missing, **when** customer KPIs are calculated, **then** the line is excluded from active/repeat counts.
- **Given** an RFM segment is shown, **when** it is used, **then** it is described as a heuristic rather than a prediction.

## US-05 — Data governance and audit

**As a data owner, I want lineage and automated controls so that I can reproduce and challenge every total.**

- **Given** a fact row, **when** it is inspected, **then** `source_sheet` and `source_row` are populated.
- **Given** the star schema is built, **when** referential checks run, **then** every orphan count equals zero.
- **Given** KPI outputs are generated, **when** the control query runs, **then** `net = gross − cancellation` within £0.01.
