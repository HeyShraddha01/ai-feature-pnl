# JD Traceability

Maps every line of the target JD (Brief §16) to the artefact that proves it, with a
rationale. Built incrementally (R10); Phase 10 produces the final version covering every
JD row.

| JD line (paraphrased) | Artefact (file path) | What it proves | Rationale |
|-----------------------|----------------------|----------------|-----------|
| Agile delivery with engineering | `run.py`, `Makefile` | one-command, stage-ordered pipeline | a live-demo rerun and per-phase staging is the delivery discipline |
| SQL and independent analysis | `sql/` (Phase 3) | — | pending |
| Define and track KPIs | `config/`, `src/metrics/` (Phases 1, 4) | — | pending |

> Phase 0 skeleton entries only. The full JD row × artefact matrix is completed in
> Phase 10 and checked against Brief §16.
