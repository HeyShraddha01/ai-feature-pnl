# ADR 0015: Synthetic data is generated at startup, not committed
Status: accepted
Phase: followup-2 (Part C)   Commit: (filled after Part E rewrite)

## Problem
The dashboard needs ~2.4 M rows of synthetic data across ten Parquet tables. Committing
those files bloats the repo, invites accidental "is this real data?" confusion in a
public repo, and creates a second source of truth that can drift from
`config/assumptions.yaml`. But an empty `data/` on first load must still produce a
working dashboard.

## Information and resources available
The generator (`src/generate/generate.py::generate_all`) is deterministic (fixed seed in
`assumptions.yaml`) and fast (~2 s for the full set), so regenerating on demand is cheap.
Streamlit Community Cloud has no build step that persists a data directory across cold
starts, so any committed data would be ignored or stale anyway.

## Constraints
1. R1/R2: the data must be reproducible from config — never a hand-tweaked committed
   snapshot. Rules out committing Parquet.
2. R12: generation must not make the first screen slow (Part B's 5 s budget).
3. R8: no external build system; the guard must be a few lines in `app/dashboard.py`.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Commit the Parquet | check `data/*.parquet` into git | no startup cost | 100 MB+ of binary in git; looks like "real data"; drifts from config | rejected |
| A setup script the user runs first | `python run.py data` before launching | explicit | a hiring manager won't run it; first load shows an error | rejected |
| Generate on first load if missing | `_ensure_data()` checks for the tables, calls `generate_all()` behind a spinner | zero-setup, reproducible, cheap | ~2 s on the very first cold start | **chosen** |

## Decision
`app/dashboard.py` calls `_ensure_data()` before loading: if any of the ten Parquet
files is missing, it runs `generate_all()` (fixed seed) behind a spinner, then caches the
read with `st.cache_data`. `data/` stays gitignored. Reproducibility is guaranteed by the
seed in `assumptions.yaml` (ADR 0004), not by a committed snapshot.

## Where it lives
`app/dashboard.py` (`_ensure_data`, `_load`), `.gitignore` (excludes `data/`),
`src/generate/generate.py`.

## Consequences
Gets easier: a fresh clone (Part F) runs with zero setup; the data can never contradict
the config because it is derived from it. Gets harder: the very first cold start pays
~2 s of generation; every `data/` change is a function of config, so regenerating after
an assumption edit is the only way to see the effect (which is the point).

## Failure modes and error handling
If generation fails (bad config), `load_assumptions` raises with the key named, and the
spinner is replaced by the traceback — fail loud, no empty dashboard.

## Security and privacy
Only synthetic data is produced; no network or real input is read (ADR 0003).

## Scale and performance
Generation is vectorised and measured at ~2 s; `_load` and `_screen1` are `st.cache_data`
so subsequent reruns reuse the Parquet on disk.

## Interview questions this answers
1. Why is `data/` empty in the repo?
2. How do you know a fresh clone shows the same numbers as yours?
3. What happens if the generator and the committed config disagree?
