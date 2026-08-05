# User Acceptance Test Plan

## Purpose

Confirm that the decision system satisfies the business definitions and can be trusted by non-technical reviewers. “Actual result” records the verified portfolio build; business sign-off remains not applicable because this is a public-data case.

| Test ID | Requirement | Test | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| UAT-01 | BR-01 / FR-03 | Recalculate net sales from exported totals | £20,972,594.57 − £1,527,415.00 = £19,445,179.57 | Exact match | Pass |
| UAT-02 | BR-02 / FR-04 | Sum country gross sales | Matches fact gross sales within £0.01 | Match | Pass |
| UAT-03 | BR-02 / FR-04 | Sum product net sales | Matches fact net sales within £0.01 | Match | Pass |
| UAT-04 | BR-03 | Compare known-customer sales to total sales | Customer table excludes null IDs; total sales retains them | 84.60% known-customer gross coverage | Pass |
| UAT-05 | BR-04 | Inspect cancellation KPI numerator/denominator | Amount and rate use governed definition | £1,527,415 / £20,972,594.57 = 7.28% | Pass |
| UAT-06 | BR-05 / FR-01 | Sample fact lineage | Every sampled row has sheet and source-row values | Populated | Pass |
| UAT-07 | BR-06 / FR-08 | Execute SQL orphan checks | All four orphan counts = 0 | 0 / 0 / 0 / 0 | Pass |
| UAT-08 | BR-06 / FR-08 | Execute unit tests | All deterministic tests pass | 6 tests passed, including classification and public customer-reference protection | Pass |
| UAT-09 | NFR-04 | Run full pipeline on reference laptop | Completes under 5 minutes | 60.2 seconds in the final one-command run | Pass |
| UAT-10 | NFR-05 | Review dashboard at full resolution | Labels, units and caveats are legible; no overlap | Visually verified | Pass |
| UAT-11 | BR-08 | Open workbook and presentation | Files open; titles, sources and limitations present | 11 workbook sheets and 10 sourced slides rendered; slide overflow test passed | Pass |
| UAT-12 | NFR-01 | Run `scripts/run_all.sh` | Tests and full project build complete without manual edits | Final run completed; output validator passed twice and consistency audit passed | Pass |
| UAT-13 | BR-04 / FR-08 | Run `scripts/audit_consistency.py` | Classification, denominators, fact totals, public references, report tables and Excel controls reconcile | 12/12 checks passed | Pass |

## Exit criteria

- All Must requirements have at least one passed UAT test.
- No Critical/High artifact-layout defect remains.
- Workbook formula scan returns zero error matches and the presentation contains source-note blocks on all 10 slides.
