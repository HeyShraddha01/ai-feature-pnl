#!/usr/bin/env python3
"""run.py — one-command pipeline entry point.

Responsibility: expose each build stage as a subcommand and run them in dependency
order for `all`. Inputs: none (each stage reads its own config). Outputs: staged
artefacts in data/, outputs/, docs/. ADR 0009.

Usage: python3 run.py {data|sql|metrics|excel|simulate|experiment|sizing|app|test|all}
"""
from __future__ import annotations

import argparse
import subprocess
import sys

# Dependency order for `all`. One entry per stage. `test` runs last so a pipeline can
# only be declared complete once its checks pass (ADR 0009: verification is a stage).
STAGES: tuple[str, ...] = (
    "data",
    "sql",
    "metrics",
    "excel",
    "simulate",
    "experiment",
    "sizing",
    "app",
    "test",
)


def _noop(name: str) -> None:
    """Explicit placeholder: report the stage and succeed so `all` exits cleanly."""
    print(f"[run] {name}: not implemented yet (no-op in this phase)")


def stage_data() -> None:
    """Generate synthetic Parquet into data/ from config/assumptions.yaml (Phase 2)."""
    from src.generate.generate import generate_all

    print("[run] data: generating synthetic Parquet into data/")
    summary = generate_all()
    for name, count in summary.items():
        print(f"[run] data:   {name}: {count} rows")


def stage_sql() -> None:
    """Run sql/q01..q11 through DuckDB and write outputs/sql_results/ (Phase 3)."""
    import duckdb
    import pathlib

    out = pathlib.Path("outputs/sql_results")
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb_connection()
    for path in sorted(pathlib.Path("sql").glob("q*.sql")):
        sql = path.read_text()
        result = con.execute(sql).df()
        name = path.stem.split("_", 1)[0]
        result.to_csv(out / f"{name}.csv", index=False)
        print(f"[run] sql: {path.name} -> {out / (name + '.csv')} ({len(result)} rows)")


def duckdb_connection(data_dir: str = "data"):
    """Return a DuckDB connection with data/*.parquet registered as views (ADR 0009).

    The SQL files reference the views by name, so the query bodies stay portable to a
    warehouse; only the view registration is DuckDB-specific.
    """
    import duckdb

    con = duckdb.connect()
    tables = (
        "users", "payments", "app_events", "ai_events", "outcomes",
        "support_costs", "experiment_assignments", "nudges", "merchants",
        "lending_applications",
    )
    for name in tables:
        con.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM read_parquet('{data_dir}/{name}.parquet')")
    return con


def stage_metrics() -> None:
    """Compute funnel/cohort/KPI metrics and write the scorecard (Phase 4)."""
    import pathlib

    import pandas as pd

    from src.metrics.scorecard import kpi_scorecard

    d = pathlib.Path("data")
    tables = {
        name: pd.read_parquet(d / f"{name}.parquet")
        for name in ("payments", "app_events", "ai_events", "outcomes", "support_costs")
    }
    scorecard = kpi_scorecard(
        tables["payments"], tables["app_events"], tables["ai_events"],
        tables["outcomes"], tables["support_costs"],
    )
    out = pathlib.Path("outputs/kpi_scorecard.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    scorecard.to_csv(out, index=False)
    print(f"[run] metrics: wrote {out} ({len(scorecard)} KPIs)")


def stage_excel() -> None:
    """Build the Excel workbook, RICE table and Jira backlog (Phases 5, 9)."""
    import pathlib

    from src.export.excel import build_workbook
    from src.export.roadmap import rice_table, write_jira_csv

    path = build_workbook()
    print(f"[run] excel: wrote {path}")
    out = pathlib.Path("outputs")
    rice_table().to_csv(out / "roadmap_rice.csv", index=False)
    jira = write_jira_csv()
    print(f"[run] excel: wrote {jira} and outputs/roadmap_rice.csv")


def stage_simulate() -> None:
    """Replay conversations under P0/P1/P2 policies (Phase 6)."""
    import pathlib

    import pandas as pd

    from src.config import load_policies, load_slos
    from src.metrics.slo import slo_statuses
    from src.simulate.replay import compare_policies, replay_under_policy, sensitivity_dispute_cutoff

    ai = pd.read_parquet("data/ai_events.parquet")
    outcomes = pd.read_parquet("data/outcomes.parquet")
    policies = load_policies()
    slos = load_slos()

    out_dir = pathlib.Path("outputs")
    cmp = compare_policies(ai, outcomes, policies)
    cmp.to_csv(out_dir / "policy_comparison.csv", index=False)

    status_rows = []
    for policy in ("P0", "P1", "P2"):
        base = replay_under_policy(ai, outcomes, policy, policies)
        resolved = int(base.still_resolved_7d.sum())
        metrics = {
            "cost_per_resolved": float(base.new_cost.sum()) / resolved,
            "resolution_rate_7d": float(base.still_resolved_7d.mean()),
            "recovery_24h": float(base.recovered_24h.mean()),
            "repeat_contact_rate": float(base.repeat_contact_7d.sum()) / max(int((base.outcome == "resolved").sum()), 1),
            "share_capped": float(base.capped.mean()),
        }
        st = slo_statuses(metrics, slos)
        st["policy"] = policy
        status_rows.append(st)
    pd.concat(status_rows).to_csv(out_dir / "slo_status_by_policy.csv", index=False)

    sens = sensitivity_dispute_cutoff(ai, outcomes, policies)
    sens.to_csv(out_dir / "policy_sensitivity.csv", index=False)
    print(f"[run] simulate: wrote policy_comparison.csv, slo_status_by_policy.csv, policy_sensitivity.csv")


def stage_experiment() -> None:
    """Power calc, A/B readout and holdout attribution (Phase 7)."""
    import pathlib

    import pandas as pd

    from src.config import load_slos
    from src.experiment.attribution import attribute_nudge
    from src.experiment.power import sample_size_two_proportions
    from src.experiment.readout import experiment_readout

    outcomes = pd.read_parquet("data/outcomes.parquet")
    payments = pd.read_parquet("data/payments.parquet")
    assignments = pd.read_parquet("data/experiment_assignments.parquet")
    ai = pd.read_parquet("data/ai_events.parquet")
    nudges = pd.read_parquet("data/nudges.parquet")

    n_per_arm = sample_size_two_proportions(0.30, 0.33)
    readout = experiment_readout(outcomes, payments, assignments, ai, load_slos())
    attrib = attribute_nudge(nudges)

    out = pathlib.Path("outputs")
    lines = [
        f"power: {n_per_arm} users per arm (baseline 30%, MDE 3pp, alpha 0.05, power 0.8)",
        f"readout: {readout['decision']} — {readout['reason']}",
        f"readout: control recovery {readout['primary']['p1']:.3f} vs treatment {readout['primary']['p2']:.3f}",
        f"attribution: last-touch {attrib['last_touch_recovered_per_1000']:.1f} vs incremental "
        f"{attrib['incremental_recovered_per_1000']:.1f} recovered per 1000 nudges "
        f"(holdout baseline {attrib['holdout_recovery_rate']:.3f})",
    ]
    (out / "experiment_readout.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def stage_sizing() -> None:
    """Size lending segments and write the recommendation (Phase 8)."""
    import pathlib

    from src.config import load_assumptions
    from src.sizing.segments import recommendation, segment_sizing, sizing_sensitivity

    a = load_assumptions()
    sizing = segment_sizing(a["lending_segments"], a["lending_ai_check_cost_inr"])
    sens = sizing_sensitivity(a["lending_segments"], a["lending_ai_check_cost_inr"])
    out = pathlib.Path("outputs")
    sizing.to_csv(out / "lending_sizing.csv", index=False)
    sens.to_csv(out / "lending_sensitivity.csv", index=False)
    rec = recommendation(sizing)
    (out / "lending_recommendation.txt").write_text(rec + "\n")
    print(f"[run] sizing: wrote lending_sizing.csv, lending_sensitivity.csv, lending_recommendation.txt")
    print(rec)


def stage_app() -> None:
    """Generate the deck charts and report the dashboard launch command (Phase 10)."""
    import pathlib

    import pandas as pd

    from src.config import load_assumptions, load_slos
    from src.export.charts import build_all_charts

    names = ("users", "payments", "app_events", "ai_events", "outcomes",
             "support_costs", "experiment_assignments", "nudges", "merchants",
             "lending_applications")
    d = {n: pd.read_parquet(f"data/{n}.parquet") for n in names}
    charts = build_all_charts(d, load_assumptions(), load_slos())
    print(f"[run] app: wrote {len(charts)} charts to outputs/charts/")
    print("[run] app: launch the dashboard with `.venv/bin/python -m streamlit run app/dashboard.py`")


def stage_test() -> None:
    """Run the pytest suite; non-zero exit on failure."""
    print("[run] test: python3 -m pytest")
    result = subprocess.run([sys.executable, "-m", "pytest"], check=False)
    if result.returncode != 0:
        sys.exit(result.returncode)


STAGE_FUNCS = {
    "data": stage_data,
    "sql": stage_sql,
    "metrics": stage_metrics,
    "excel": stage_excel,
    "simulate": stage_simulate,
    "experiment": stage_experiment,
    "sizing": stage_sizing,
    "app": stage_app,
    "test": stage_test,
}


def main(argv: list[str] | None = None) -> int:
    # Line-buffer stdout so stage logs interleave correctly with subprocess output.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)

    parser = argparse.ArgumentParser(description="AI Feature P&L pipeline (ADR 0009)")
    parser.add_argument(
        "stage",
        choices=[*STAGE_FUNCS, "all"],
        help="stage to run, or `all` to run every stage in dependency order",
    )
    args = parser.parse_args(argv)

    if args.stage == "all":
        for name in STAGES:
            print(f"[run] stage: {name}")
            STAGE_FUNCS[name]()
        print("[run] all: done")
        return 0

    STAGE_FUNCS[args.stage]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
