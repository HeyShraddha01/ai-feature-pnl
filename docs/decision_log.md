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
