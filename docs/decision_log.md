# Decision Log

Every PM decision, dated and with its reason, so the repo's choices can be audited
independently of the code. Entries marked **AUTONOMOUS DEFAULT — review** are decisions
I made without asking because the build is running autonomously (R9 checkpoint stops are
overridden for this build); review them and correct anything you would have decided
differently.

Format: `YYYY-MM-DD — Decision · Options considered · Why chosen`

---

## Working-mode override (build-wide)

- **2025-12-11 — Run autonomously through Phases 0–10, stopping only at FINAL CHECKPOINT.**
  Overrides R9's checkpoint stops for this build. All other rules (R1–R8, R10–R14) apply
  in full. Reason: user instruction. Where a question would have been asked, the most
  reasonable default is chosen and logged below as "AUTONOMOUS DEFAULT — review".

## Phase 0

- **2025-12-11 — Use `python3` (not `python`) as the interpreter, with a thin `Makefile`
  shim.** · Options: (a) rely on `python` — not on this machine's PATH, only `python3`
  (3.13.9); (b) Makefile-only — not portable and the Phase 0 acceptance names
  `python run.py all`; (c) `run.py` only; (d) `run.py` + Makefile shim. · Chose (d): the
  acceptance command runs verbatim, `make all` still works, and the shim is one line per
  stage. **AUTONOMOUS DEFAULT — review.**

- **2025-12-11 — Keep the repo local with no git remote for now.** · Options: (a) init
  local only; (b) push to a GitHub repo. · Chose (a): no remote was specified and pushing
  is explicitly disallowed without asking; a remote can be added at the end. The repo is
  created at `the project workspace/ai-feature-pnl/` (workspace-local, not the local disk — there is
  nothing to clone; this is a fresh scaffold). **AUTONOMOUS DEFAULT — review.**

- **2025-12-11 — Pin `duckdb==1.3.0` in `requirements.txt` now; install at Phase 3.**
  · Options: leave duckdb unpinned (violates R8/"pin versions"); install immediately
  (Phase 0 doesn't need it, R12 cost-awareness). · Chose pin-now-install-later: the pin
  is the only dependency not verified locally, so it will be confirmed (and corrected if
  needed) at install time in Phase 3. **AUTONOMOUS DEFAULT — review.**

- **2025-12-11 — `app` stage in `run.py all` is a no-op that prints the launch command.**
  · Options: (a) launch Streamlit inside `all` — blocks the pipeline on a web server and
  breaks non-interactive acceptance; (b) report the command only. · Chose (b): the
  dashboard is interactive and starts via `streamlit run app/dashboard.py`, not as a
  pipeline stage. **AUTONOMOUS DEFAULT — review.**

## Cross-cutting: companion brief version (affects every phase)

- **2025-12-11 — The build prompt cites `the v2 brief`, but only the
  v1 concept doc exists (`the v1 brief`, 15 sections,
  "Status: Concept document, no code yet"). No v2 was found anywhere on disk.** ·
  Options: (a) stop and ask — not a hard blocker, and the run is meant to be autonomous;
  (b) proceed using v1 + the build prompt's inline specifications + "own design". ·
  Chose (b): v1 contains the core content (idea, metric tree, worked example, 4 SLOs,
  4 policy intents, 9-step process, sources §11, ground rules §14), the build prompt
  states most concrete numbers inline (calibration targets, ₹21.8/₹21,00,000 worked
  example, 3,760/arm power calc, 8,000/4,500/1,680 lending, six RICE scores, JD map),
  and v1 §14 explicitly says structures/metrics/thresholds are "your own design".
  Where the build prompt says "exactly as Brief §N" but no such detail exists, the
  deliverable is designed from the brief's principles and marked "designed (v2 brief not
  available)" in the doc itself. No metric result is invented to look better (R14);
  every number traces to assumptions.yaml and is labelled synthetic (R1/R3/R6).
  **AUTONOMOUS DEFAULT — review.**

## Phase 3

- **2025-12-11 — DuckDB is installed in a workspace-local `.venv` (created with
  `--system-site-packages`).** · Options: (a) `pip install duckdb` into the system
  site-packages — fails with `EPERM` on `system site-packages` (the a restricted environment confines
  writes to the workspace); (b) workspace venv. · Chose (b): the venv reuses the system
  pandas/numpy/scipy/openpyxl/streamlit/plotly (via `--system-site-packages`) and adds
  only duckdb, so the interpreter is `.venv/bin/python` and `make all` uses it. The
  pinned `duckdb==1.3.0` resolved correctly. **AUTONOMOUS DEFAULT — review.**

## Phase 7

- **2025-12-11 — The A/B treatment effect and nudge recovery are generated from config
  (`assumptions.yaml`: `experiment.*`, `nudge.*`), not fabricated in the readout.** ·
  Options: (a) bake the effect into the generator so the readout reads real data;
  (b) simulate the experiment inside readout.py. · Chose (a): the calibration data then
  carries a real signal, the calibration test checks the control arm (30%) and treatment
  arm (33%), and the readout is honest statistics over data rather than a canned result.
  Duplicate-debit complaints and wrong-answer rate are not metered in the synthetic data
  and are marked `TODO(source)` rather than invented (R7/R14). **AUTONOMOUS DEFAULT — review.**
