# AGENTS.md — AI Feature P&L (UPI Consumer Payments Portfolio)

Project memory for any contributor and any contributor. The single source of truth for the
rules, stack and layout below is `the build prompt` (the build prompt); this
file is a faithful copy of its Sections 2–5 so the rules live in the repo.

## Non-negotiable rules

| # | Rule | Rationale |
|---|------|-----------|
| R1 | All data is synthetic, generated from `config/assumptions.yaml` with a fixed random seed. | Reproducible, and no real or company data can leak in. |
| R2 | Never use, name or imitate internal data or systems of a real company, a real bank or any company. Do not claim any company has these features or problems. | The brief's disclaimer must stay true (Brief §20). |
| R3 | Every chart, table and slide that shows a number carries the label **"Synthetic, illustrative"**. | Prevents synthetic results being read as real. |
| R4 | No chat text, names, phone numbers, VPAs or account numbers in any table. Amounts are stored only as bands. | Privacy by design; mirrors DPDP Act thinking (Brief §5.1). |
| R5 | Every assumption lives in `config/assumptions.yaml` with a one-line comment explaining it. No magic numbers in code. | Makes the "synthetic data proves itself" risk visible and testable (Brief §20). |
| R6 | Simulation and experiment outputs are described as "under stated assumptions", never as proven results. | Honest framing; correlation is directional. |
| R7 | Do not invent citations. Where a source is needed, add a `TODO(source)` with the source name from Brief §17 for the human to verify. | The brief says sources must be read before citing. |
| R8 | Keep infrastructure minimal: local files, DuckDB, Streamlit. No cloud services, no auth, no Docker unless asked. | Scope creep into infrastructure is a named risk (Brief §20). |
| R9 | Work phase by phase. At each **CHECKPOINT**, stop, summarise what changed and what to review, and wait. | Keeps the human in control of decisions a PM must own. |
| R10 | Every file you create gets an entry in `docs/jd_traceability.md` (Phase 10 builds the final version). | The user asked that everything be mapped with a reason. |
| R11 | Prefer small, readable code over clever code. Comments explain *why*, not *what*. | The candidate has to walk through it in an interview. |
| R12 | Be cost-aware in your own work: read only the files you need, avoid re-reading large files, and do not regenerate data unless the config changed. | The project is about AI cost discipline; the build should practise it. |
| R13 | Write the ADR before the code it describes, and one commit per task with the reason in the message. | The repo must carry its own evidence for interview questions. |
| R14 | Never invent a limitation, metric result or commit to make the story look better. | Interview answers must survive follow-up questions. |

## Build for explainability (interview and Rederive ready)

- **Decision records (ADRs).** One per decision in `docs/adr/NNNN-short-title.md`,
  written in the phase where the decision is made, *before* the code. Use the template
  in the build prompt (Problem / Information / Constraints / Options / Decision / Where
  it lives / Consequences / Failure modes / Security / Scale / Interview questions).
- **Git history as evidence.** Commit at the end of every task (never one giant commit
  per phase). Message format: `<type>(<area>): <what> — because <why>` with a body
  carrying `ADR: NNNN` and the constraint that forced the change. Types: `feat`, `fix`,
  `refactor`, `test`, `docs`, `chore`. Tag each finished phase `phase-0` … `phase-10`.
  Fill each ADR's `Commit:` line with the real hash after its code is committed.
- **Simple first, then improved.** Three decisions get a deliberately simple first
  version whose limit is shown by real output, then replaced in a separate commit, with
  the ADR superseded (not deleted):
  - ADR 0001 — monthly AI cost ÷ monthly resolutions → per-journey join (limit: cannot
    say which intents/conversations lose money).
  - ADR 0005 — metrics in pandas only → SQL file as source + Python cross-check (limit:
    a duplicated definition gives two different answers).
  - ADR 0007 — one global token cap → per-intent policy table (limit: dispute
    conversations cut off mid-answer in simulation).
- **Architecture guide.** `docs/ARCHITECTURE.md` kept current from Phase 2: entry points,
  module map, data flow (Mermaid), dependencies, error handling, security/privacy, scale
  notes.
- **Code that can be walked through.** Name functions after the decision they implement
  (`join_cost_to_outcome`, `status_for_slo`, `apply_intent_policy`,
  `replay_under_policy`, `sample_size_two_proportions`). Every module starts with a ≤3
  line docstring: responsibility, inputs, outputs, ADR number. Validate every config file
  on load (required keys, types, ranges) and fail naming the bad key. Never create or
  edit `` (it belongs to the maintainer).

## Tech stack and why

| Choice | Used for | Rationale |
|--------|----------|-----------|
| Python 3.11+ | generator, metrics, simulation | standard for analysis; readable |
| DuckDB | all SQL over Parquet/CSV | real SQL (window functions, CTEs) with zero setup; portable to BigQuery/Postgres |
| pandas, numpy | data generation and shaping | familiar to any reviewer |
| scipy / statsmodels | power calculation, significance tests | shows the candidate can size and read an experiment |
| openpyxl | unit-economics workbook with live formulas | finance works in spreadsheets, so the model must exist there |
| Streamlit + Plotly | prototype dashboard | fast to build, easy to demo, looks like an analytics tool |
| PyYAML | assumptions and policy config | the PM-owned policy table lives in a file the PM can edit |
| pytest | checks and reconciliation | proves the brief's numbers are reproduced exactly |
| Markdown docs | PRD, BRD, metric dictionary, readouts | pastes straight into Confluence |
| CSV export | Jira backlog | Jira imports CSV natively |

Pin versions in `requirements.txt`; well-established versions only.

## Repository layout

```
ai-feature-pnl/
├── AGENTS.md                      # this file
├── README.md                      # 2-minute tour for a hiring panel; funnel first
├── requirements.txt
├── config/                        # every PM decision as editable data
│   ├── assumptions.yaml           # every synthetic number, commented (R5)
│   ├── policies.yaml              # guardrail policy table (PM-owned)
│   ├── slos.yaml                  # economic SLO targets and status rules
│   └── event_taxonomy.yaml        # events, properties, owners
├── src/
│   ├── generate/                  # synthetic data generator
│   ├── metrics/                   # funnel, cohort, P&L, SLO calculators
│   ├── simulate/                  # policy replay
│   ├── experiment/                # power calc, A/B readout, attribution
│   ├── sizing/                    # lending segment sizing
│   └── export/                    # Excel workbook, Jira CSV
├── sql/                           # q01…q11, one business question each
├── data/                          # generated Parquet (git-ignored)
├── app/dashboard.py               # Streamlit app
├── docs/
│   ├── 01_problem_personas_journey.md
│   ├── 02_telemetry_contract.md
│   ├── 03_metric_dictionary.md
│   ├── 04_sql_findings.md
│   ├── 05_unit_economics.md
│   ├── 06_slos_and_policies.md
│   ├── 07_simulation_and_experiment_readout.md
│   ├── 08_lending_segment_sizing.md
│   ├── 09_PRD.md, 09_BRD.md, 09_roadmap_rice.md
│   ├── ARCHITECTURE.md
│   ├── adr/                       # 0001…0009 decision records
│   ├── decision_log.md            # every PM decision with date and reason
│   └── jd_traceability.md         # JD line → artefact → rationale
├── outputs/
│   ├── unit_economics.xlsx
│   ├── jira_backlog.csv
│   └── charts/                    # PNGs for the deck
└── tests/
```
