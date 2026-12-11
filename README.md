# AI Feature P&L — UPI Consumer Payments Portfolio

> **Portfolio project · All data synthetic and illustrative · No company data · No affiliation implied.**

A portfolio prototype that shows a product manager deciding whether an AI help feature
on a **failed or pending UPI payment screen** is worth what it costs — using a payment
funnel, product analytics, SQL, a unit-economics model, economic SLOs, a guardrail-policy
simulation, an A/B readout and a lending segment-sizing model.

<!-- LIVE-APP-BADGE: add your Streamlit Community Cloud badge here, e.g.:
     [![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://<your-app>.streamlit.app)
     Live app: https://<your-app>.streamlit.app -->

![Screen 1 — the 30-second read](docs/img/screen1.png)

## The story

A failed UPI payment is a stressful moment. An AI assistant that explains the failure and
offers a safe retry can recover payments and deflect support contacts — but every AI call
has a real cost, and UPI carries no direct fee to cover it. This project gives the feature
its own profit and loss: a funnel (who drops off before the first answer), a cost-per-
resolved-outcome (≈ ₹21.8), an **incremental margin versus a no-AI baseline** (the honest
question: is the AI cheaper than doing nothing?), economic SLOs that engineering enforces
through runtime guardrails, an A/B test to prove recovery, and a lending expansion the
same framework can size. Everything is synthetic, seeded and reproducible — the point is
the method, not the numbers.

## Run it

On Streamlit Community Cloud, select **Python 3.12**; the app generates its synthetic data
on first load (fixed seed). Locally:

```bash
python3 -m venv --system-site-packages .venv      # first time only
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py all                        # generate + SQL + workbook + simulate + experiment + sizing + tests
.venv/bin/python -m pytest                         # checks and reconciliation
.venv/bin/python -m streamlit run app/dashboard.py # the dashboard (Screen 1 + detail tabs)
```

The dashboard opens on **Screen 1 — the 30-second read** (verdict, KPI strip, funnel,
"where the money leaks", what I'd do next), with seven detail tabs below, each named as a
question.

## What's where

| Where | What |
|-------|------|
| `config/` | every PM-owned number and rule (`assumptions.yaml`, `event_taxonomy.yaml`, `policies.yaml`, `slos.yaml`, `publish_safety.yaml`) |
| `src/` | generator, metrics, simulator, experiment, sizing, export |
| `app/` | the Streamlit dashboard (`dashboard.py`, `narrative.py`, `theme.py`) |
| `sql/q01…q11` | one business question each, run through DuckDB |
| `docs/` | problem → telemetry → metrics → SQL → unit economics → SLOs → simulation → lending → PRD/BRD/RICE |
| `docs/adr/` | the decision log — see the [ADR index](docs/adr/) |
| `docs/jd_traceability.md` | each JD line → artefact → rationale |
| `outputs/` | `unit_economics.xlsx`, `jira_backlog.csv`, `charts/` (deck PNGs) |

## The rules this repo was built under

`AGENTS.md` — synthetic data with a fixed seed, banded amounts (no PII), every number in
config, decisions recorded as ADRs with one commit per task, honest "simple first, then
improved" evolution, and never inventing a result.

## Licence

[MIT](LICENSE)
