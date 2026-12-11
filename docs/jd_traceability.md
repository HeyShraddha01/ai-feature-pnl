# JD Traceability

Maps every line of the target JD (Brief §16) to the artefact that proves it, with a
rationale. Built incrementally (R10); Phase 10 produces the final version covering every
JD row.

| JD line (paraphrased) | Artefact (file path) | What it proves | Rationale |
|-----------------------|----------------------|----------------|-----------|
| Agile delivery with engineering | `run.py`, `Makefile` | one-command, stage-ordered pipeline | a live-demo rerun and per-phase staging is the delivery discipline |
| Requirement gathering | `docs/01_problem_personas_journey.md` | problem statement, 3 personas, 7-step journey, drop-off hypotheses | requirements before measurement |
| Working with engineering | `config/event_taxonomy.yaml`, `docs/02_telemetry_contract.md` | one-page telemetry contract with owners, types, tool mapping | the PM defines *what* is measurable; engineering defines *how* |
| SQL and independent analysis | `sql/q01…q11`, `docs/04_sql_findings.md`, `run.py` (sql stage) | eleven business questions answered in real SQL (CTEs, window functions, joins) with one finding + one action each | SQL proficiency with DuckDB, portable to BigQuery/Postgres |
| Define and track KPIs | `docs/03_metric_dictionary.md`, `src/metrics/scorecard.py`, `outputs/kpi_scorecard.csv` | every metric with formula, grain, JD line; a scorecard grouped Adoption/Experience/Business impact/Economics/Guardrails | metrics designed before data, then computed consistently (ADR 0011) |
| Monitor performance, feedback, improve | `src/metrics/`, `docs/04_sql_findings.md` | funnel, retention, DAU/MAU, frequency computed in SQL and Python and reconciled | two implementations catch definition drift (ADR 0005 → 0011) |
| GA4, Firebase, Mixpanel, Amplitude | `docs/02_telemetry_contract.md` (tool mapping) | event → tool name mapping | analytics-tool literacy |
| Data privacy | `config/event_taxonomy.yaml`, `tests/test_config_validation.py`, `docs/adr/0003-*.md` | no-PII schema enforced by a test | DPDP Act thinking (R4) |
| Data analysis; financial services context | `src/generate/generate.py`, `config/assumptions.yaml`, `tests/test_calibration.py` | reproducible synthetic dataset calibrated to the brief's worked example | synthetic data proves itself via documented assumptions (R1/R5) |
| Finance collaboration | `src/metrics/join.py`, `docs/adr/0004-*.md` | cost joined to outcome per journey; concentration made visible | the P&L answers "which conversations lose money" |

> Incremental entries through Phase 2. The full JD row × artefact matrix is completed in
> Phase 10 and checked against Brief §16.
