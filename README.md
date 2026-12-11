# AI Feature P&L — UPI Consumer Payments Portfolio

A portfolio prototype that shows a product manager deciding whether an AI help feature
on a **failed or pending UPI payment screen** is worth what it costs — using a payment
funnel, product analytics, SQL, a unit-economics model, economic SLOs, a guardrail
policy simulation, an A/B readout and a lending segment-sizing model.

> **Synthetic, illustrative.** Every number is synthetic, generated from
> `config/assumptions.yaml` with a fixed seed. Nothing here is real or company data.

## The story in two minutes (funnel first)

1. **Funnel.** 400,000 failed/pending UPI screens → 25% open the AI assistant →
   ~100,000 conversations → 55% resolved-and-still-resolved → 30% recover within 24h.
2. **Where the money leaks.** The top 10% of conversations drive ~42% of AI cost — a
   looping/dispute tail, not the average (`sql/q03`, `outputs/charts/05_concentration.png`).
3. **Is it worth it?** Cost per resolved outcome ≈ ₹21.8; value created ₹33,00,000;
   net margin ₹21,00,000 (worked example) — or ≈₹5,90,000 once escalation is counted
   (`outputs/unit_economics.xlsx`).
4. **Guardrails.** A global token cap cuts cost ~40% but truncates dispute conversations
   mid-answer; the per-intent policy table keeps the savings without the harm
   (`src/simulate/replay.py`).
5. **Proof.** An A/B test sized at ~3,760 users/arm, and holdout attribution that shows
   last-touch over-credits ~4× (`src/experiment/`).
6. **Upside.** Lending sizing: 8,000 / 4,500 / 1,680 loans, ₹120 / 90 / 42 cr disbursal —
   "biggest" ≠ "best next" (`src/sizing/`).

## Run it

```bash
python3 -m venv --system-site-packages .venv   # first time (duckdb lives here)
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py all                     # generate + SQL + workbook + simulate + experiment + sizing + tests
.venv/bin/python -m pytest                      # checks and reconciliation
.venv/bin/python -m streamlit run app/dashboard.py   # the dashboard (funnel-first)
```

The dashboard has six tabs — **Funnel, Retention, Feature P&L, SLOs and Policies,
Experiment, Lending sizing** — each labelled "Synthetic, illustrative".

## What's where

| Where | What |
|-------|------|
| `config/` | every PM-owned number and rule (`assumptions.yaml`, `event_taxonomy.yaml`, `policies.yaml`, `slos.yaml`) |
| `src/` | generator, metrics, simulator, experiment, sizing, export |
| `sql/q01…q11` | one business question each, run through DuckDB |
| `docs/` | problem → telemetry → metrics → SQL → unit economics → SLOs → simulation → lending → PRD/BRD/RICE |
| `docs/adr/` | 12 decision records, three showing a superseded "simple first" version |
| `docs/jd_traceability.md` | every JD line → artefact → rationale |
| `outputs/` | `unit_economics.xlsx`, `jira_backlog.csv`, `charts/` (10-slide deck) |

## The rules this repo was built under

`AGENTS.md` — synthetic data with a fixed seed, banded amounts (no PII), every number in
config, decisions recorded as ADRs with one commit per task, honest "simple first, then
improved" evolution, and never inventing a result.
