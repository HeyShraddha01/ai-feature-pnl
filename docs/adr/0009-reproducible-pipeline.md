# ADR 0009: Reproducible pipeline and verification
Status: accepted
Phase: 0   Commit: <hash, filled in after commit>

## Problem
A hiring panel should be able to rerun the entire prototype live, and the candidate
must be able to prove that every number shown (workbook, dashboard, docs) comes from
the same data and the same code. Without a single, ordered entry point, the stages
(generate → SQL → metrics → Excel → simulate → experiment → sizing → dashboard → tests)
would drift apart and a reviewer could not tell which step produced which output.

## Information and resources available
At Phase 0 we have only the build prompt: the target stage list (Section 6), the
requirement that `python run.py all` exit cleanly even when steps are no-ops (Phase 0
acceptance), and a local Python 3.13 environment with pytest but not yet DuckDB. No data
or metrics code exists yet.

## Constraints
1. R8 (minimal infrastructure): no cloud, no orchestrator, no Docker. Rules out Airflow,
   Dagster, Prefect, `make` as the *only* entry point (make is fine as a thin shim).
2. R11 (small, readable code): the entry point must be walkable line-by-line in an
   interview. Rules out a framework with implicit magic or many layers.
3. R9/R13 (phase discipline, one commit per task): stages must be addable incrementally
   so each phase commits its own stage without rewriting the runner. Rules out a single
   monolithic script that has to change wholesale each phase.
4. Cross-platform local use: the acceptance command is literally `python run.py all`.
   Rules out a shell-only pipeline that depends on bash.
5. R12 (cost-aware): a stage that has already produced fresh output must not redo work
   unless its input config changed. Rules out a runner that always regenerates.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Pure `Makefile` | one target per stage, `make all` | familiar, dependency-aware | bash-specific, less walkable for a Python interview, `python run.py` acceptance unmet | rejected: acceptance names `run.py`, and Make is not portable to Windows reviewers |
| Bash script `run.sh` | a shell wrapper calling python scripts | trivial | not portable, hard to add Python-level error handling | rejected: portability + R11 |
| `run.py` with a stage registry + no-op stubs | argparse subcommands; `all` runs stages in order, each a small callable | Python-native, walkable, incremental, satisfies acceptance verbatim | must maintain the ordered list by hand | **chosen** |
| `run.py` + thin `Makefile` shim | Makefile delegates each target to `python3 run.py <stage>` | both entry points work; `make` users get convenience | two files to keep in sync | chosen as a shim on top of the chosen option |

## Decision
`run.py` exposes one subcommand per stage (`data`, `sql`, `metrics`, `excel`,
`simulate`, `experiment`, `sizing`, `app`, `test`, `all`) backed by a small, explicitly
ordered registry. Each stage is a no-op placeholder that prints its name and exits 0
until its phase implements it; `all` runs them in dependency order and fails (non-zero)
if any stage fails. A thin `Makefile` delegates to `python3 run.py` for `make all` /
`make <stage>` convenience.

## Where it lives
`run.py` (`STAGES` tuple, `main()`), `Makefile` (`all`, and one target per stage
delegating to `python3 run.py <stage>`), `tests/test_smoke.py` (asserts the stage list).

## Consequences
Gets easier: rerunning everything live in an interview; adding a stage per phase without
touching the runner's shape; seeing each stage's output boundary. Gets harder: nothing
material — we now depend on Python's argparse and an ordered list we must keep in
dependency order.

## Failure modes and error handling
A stage raising an exception propagates and makes `run.py` exit non-zero with the stage
name printed, so a failed pipeline can never silently "succeed". Unknown subcommands exit
non-zero via argparse. `all` stops at the first failing stage (fail fast) rather than
continuing with stale inputs.

## Security and privacy
The runner executes local Python only; it takes no network input and touches no secrets.
It writes only inside the repo (data/, outputs/). No credentials or auth are involved.

## Scale and performance
At 10x volume the runner is unchanged; the stages it calls (generator, SQL) are the
bottleneck, not the runner. At 100x the first thing to break would be a stage's own
in-memory pandas load, not this orchestration; the runner's design already allows any
stage to be swapped for an external job without changing the CLI contract.

## Interview questions this answers
1. Why `run.py` instead of a Makefile or an orchestrator?
2. How do you know a number shown in the dashboard came from the same data as the Excel
   workbook?
3. If one stage fails in the middle of `run.py all`, what happens and why?
