# JD Traceability

Every line of the target JD (v2 Brief §16) mapped to the artefact that proves it, with a
rationale (R10). Phase 10 final version.

| JD line (paraphrased) | Artefact (file path) | What it proves | Rationale |
|-----------------------|----------------------|----------------|-----------|
| UPI and consumer payment products on a consumer app | `docs/01_problem_personas_journey.md`, `app/dashboard.py` (Funnel tab) | 7-step payment-failure journey, failure reason codes, funnel-first demo | the funnel is the surface the hiring team recognises |
| Own roadmap and lifecycle | `docs/09_roadmap_rice.md`, `src/export/roadmap.py` | Now/Next/Later + six RICE scores computed by code | prioritisation is reproducible, not hand-waved |
| Requirements into features and user stories | `config/event_taxonomy.yaml`, `docs/09_PRD.md`, `outputs/jira_backlog.csv` | telemetry contract, 4 user stories, epics+sprints | requirement → schema → story → sprint chain |
| Expand lending to new segments using data | `src/sizing/segments.py`, `docs/08_lending_segment_sizing.md` | 3 segments sized, biggest vs best-next distinguished | data-driven opportunity sizing |
| Agile delivery with engineering | `run.py`, `Makefile`, `outputs/jira_backlog.csv` | one-command staged pipeline + sprinted backlog | delivery discipline |
| Collaborate with business, ops, finance and bank partner teams | `outputs/unit_economics.xlsx`, `docs/08_*.md` (risk sign-off), `docs/09_BRD.md` | live-formula model for finance; risk ownership named | cross-functional artefacts |
| Monitor performance, feedback, improve | `src/metrics/scorecard.py`, `app/dashboard.py` (SLO tiles) | KPI scorecard + SLO status red/amber/green | continuous monitoring |
| Define and track KPIs | `docs/03_metric_dictionary.md`, `src/metrics/*` | every metric with formula + grain + SQL/Python cross-check | KPIs defined before data, then reconciled |
| Timely releases with customer focus | `config/slos.yaml`, `src/simulate/replay.py`, `docs/07_*.md` | release-gate rule (ship only if primary improves and no guardrail red) | customer experience guarded by economics |
| GA4, Firebase, Mixpanel, Amplitude | `docs/02_telemetry_contract.md` (tool mapping) | event → tool name mapping | analytics-tool literacy |
| SQL and independent analysis | `sql/q01…q11`, `docs/04_sql_findings.md` | eleven questions in real SQL (CTEs, window functions) | SQL proficiency |
| DAU/MAU, retention, activation, conversion, drop-offs, frequency, cohorts | `sql/q01,q06,q07,q08`, `src/metrics/{funnel,retention,engagement}.py` | all seven computed and reconciled SQL↔Python | full analytics vocabulary |
| PRD/BRD, prioritisation | `docs/09_PRD.md`, `docs/09_BRD.md`, `docs/09_roadmap_rice.md` | PRD, BRD, RICE | PM writing artefacts |
| Consumer app journeys and onboarding funnels | `docs/01_*.md` (payment funnel), `src/sizing/segments.py` (lending funnel) | payment + lending onboarding funnels | journey thinking |
| UPI or financial services experience | `config/event_taxonomy.yaml` (failure_reason_code), `config/policies.yaml` (regulated-answer guardrails) | UPI decline codes + money-lost dispute handling | financial-services domain |
| A/B testing, hypotheses, attribution | `src/experiment/{power,readout,attribution}.py`, `docs/07_*.md` | power ≈3,760/arm, ship/no-ship readout, holdout vs last-touch | experimentation rigour |
| Excel/Sheets and presentation tools | `outputs/unit_economics.xlsx`, `outputs/charts/` (10 PNGs) | live-formula workbook + 10-slide deck | stakeholder presentation |
| JIRA and Confluence | `outputs/jira_backlog.csv`, `docs/*.md` | importable backlog + Confluence-ready Markdown | tooling literacy |
| Cross-functional collaboration | `docs/09_PRD.md` (stakeholders), `docs/08_*.md` (risk ownership), `docs/02_*.md` (owner column) | ownership assigned per artefact | collaboration by design |
