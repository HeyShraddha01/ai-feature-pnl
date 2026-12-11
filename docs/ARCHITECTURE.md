# Architecture

Kept current from Phase 2 onwards. Entry points, module map, data flow, dependencies,
error handling, security/privacy and scale notes.

## Entry points

| Entry point | What it calls |
|-------------|---------------|
| `python3 run.py data` | `src.generate.generate.generate_all()` → writes 10 Parquet tables to `data/` |
| `python3 run.py all` | runs `data → sql → metrics → excel → simulate → experiment → sizing → app → test` in order (ADR 0009) |
| `python3 -m pytest` | `tests/` (calibration, privacy, join-key, config validation, smoke) |

## Module map

| Path | One responsibility | Imports from |
|------|--------------------|--------------|
| `config/*.yaml` | every PM-owned number and schema (assumptions, taxonomy, + policies/slos later) | — |
| `src/config.py` | load + validate config files, fail naming the bad key | PyYAML |
| `src/generate/` | synthetic data generator (ADR 0004) | `src.config`, numpy, pandas |
| `src/metrics/` | funnel/cohort/P&L/SLO calculators; currently the cost-to-outcome join (ADR 0010) | `src.config`, pandas |
| `src/simulate/` | policy replay (Phase 6) | — |
| `src/experiment/` | power calc, A/B readout, attribution (Phase 7) | — |
| `src/sizing/` | lending segment sizing (Phase 8) | — |
| `src/export/` | Excel workbook, Jira CSV (Phases 5, 9) | — |
| `sql/` | one business question per file, run via DuckDB (Phase 3) | — |
| `app/dashboard.py` | Streamlit dashboard (Phase 10) | — |

No cycles: `src/config.py` depends on nothing internal; `generate` and `metrics` read it;
later modules read `generate`'s Parquet outputs, not its internals.

## Data flow

```mermaid
flowchart LR
    C[config/assumptions.yaml] --> G[src/generate/generate.py]
    C --> T[config/event_taxonomy.yaml]
    G --> D[data/*.parquet]
    D --> M[src/metrics/join.py]
    D --> Q[sql/q01..q11]
    M --> P[P&L: cost per resolved outcome]
    Q --> F[findings]
    D --> S[src/simulate]
    D --> E[src/experiment]
    D --> Z[src/sizing]
    P --> W[outputs/unit_economics.xlsx]
    F --> DOC[docs/]
    S --> DOC
    E --> DOC
    Z --> DOC
    W --> APP[app/dashboard.py]
    DOC --> APP
```

## Dependencies

| Package | Why chosen over an alternative |
|---------|-------------------------------|
| DuckDB | real SQL (window functions, CTEs) with zero setup; queries stay portable to BigQuery/Postgres |
| pandas / numpy | vectorised generation and shaping, familiar to any reviewer |
| scipy / statsmodels | two-proportion power and significance tests (Phase 7) |
| openpyxl | unit-economics workbook with live formulas for finance |
| Streamlit + Plotly | fast prototype dashboard |
| PyYAML | PM-owned config in editable files |
| pytest | checks and reconciliation |

## Error handling

Config is validated on load in `src/config.py`; a missing key, wrong type or out-of-range
value raises `ConfigError` naming the key, and `run.py` exits non-zero rather than
silently defaulting. Calibration drift fails `tests/test_calibration.py` with the
actual-vs-target value printed.

## Security and privacy

No chat text, names, phones, VPAs or account numbers are stored; amounts are banded
(ADR 0003). `tests/test_privacy.py` enforces this on every generated dataset, and
`tests/test_config_validation.py` enforces it on the schema.

## Scale notes

For real traffic the same queries move to a warehouse (BigQuery/Postgres) instead of
DuckDB, events become a stream, and a metrics layer would cache the joins the dashboard
recomputes. The Parquet schema and SQL would not change; the pipeline would swap the
engine, not the logic.
