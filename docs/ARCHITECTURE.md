# Architecture

Kept current from Phase 2 onwards. Entry points, module map, data flow, dependencies,
error handling, security/privacy and scale notes.

## Entry points

| Entry point | What it calls |
|-------------|---------------|
| `python3 run.py data` | `src.generate.generate.generate_all()` → 10 Parquet tables in `data/` |
| `python3 run.py all` | runs `data → sql → metrics → excel → simulate → experiment → sizing → app → test` in order (ADR 0009) |
| `python3 -m pytest` | `tests/` (calibration, privacy, sql-vs-python, worked example, slo, simulation, power, sizing, rice, adr, config, smoke) |
| `.venv/bin/python -m streamlit run app/dashboard.py` | `app/dashboard.py` → Screen 1 (30-second read) + seven detail tabs, each labelled "Synthetic, illustrative" |

## Module map

| Path | One responsibility | Imports from |
|------|--------------------|--------------|
| `config/*.yaml` | every PM-owned number and schema | — |
| `src/config.py` | load + validate config files, fail naming the bad key | PyYAML |
| `src/generate/` | synthetic data generator (ADR 0004) | `src.config`, numpy, pandas |
| `src/metrics/` | funnel, retention, engagement, P&L, SLO calculators | `src.config`, pandas, scipy |
| `src/simulate/` | policy replay P0/P1/P2 (ADR 0007/0012/0008) | `src.config`, pandas, numpy |
| `src/experiment/` | power, A/B readout, holdout attribution (ADR 0008) | `src.metrics.slo`, scipy, pandas |
| `src/sizing/` | lending segment sizing | `src.config`, pandas |
| `src/export/` | Excel workbook, RICE + Jira CSV, deck charts | `src.metrics.pnl`, `src.sizing`, openpyxl, matplotlib |
| `sql/` | one business question per file, run via DuckDB | data/*.parquet |
| `app/dashboard.py` | Streamlit dashboard (funnel-first) | `src.*`, streamlit, plotly |

No cycles: `src/config.py` depends on nothing internal; `metrics`, `simulate`,
`experiment`, `sizing`, `export` read config and the Parquet outputs; `app` imports them.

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
