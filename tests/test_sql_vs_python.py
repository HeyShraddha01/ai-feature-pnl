"""SQL-vs-Python reconciliation and the ADR 0005 drift demonstration.

The "simple first" pandas-only version (ADR 0005) let one metric be defined two ways;
this test shows the drift is real (60% vs 55%), then pins the canonical definition by
asserting the Python metrics equal the SQL source of truth (ADR 0011).
"""
from __future__ import annotations

import pathlib

import pandas as pd

from run import duckdb_connection
from src.metrics.engagement import dau_mau, frequency_before_after
from src.metrics.funnel import funnel_table
from src.metrics.retention import d30_retention

SQL_DIR = pathlib.Path(__file__).resolve().parents[1] / "sql"


def _read(directory, name):
    return pd.read_parquet(directory / f"{name}.parquet")


def _sql(directory, name):
    con = duckdb_connection(data_dir=str(directory))
    return con.execute((SQL_DIR / name).read_text()).df()


def test_resolution_definition_drift_is_real(generated_data):
    """The pandas-only version could define 'resolution rate' two ways."""
    outcomes = _read(generated_data, "outcomes")
    naive = (outcomes.outcome == "resolved").mean()      # ~0.60
    canonical = outcomes.still_resolved_7d.mean()         # ~0.55
    assert abs(naive - canonical) > 0.02, f"drift expected, got {naive:.3f} vs {canonical:.3f}"


def test_python_matches_sql_funnel(generated_data):
    payments = _read(generated_data, "payments")
    outcomes = _read(generated_data, "outcomes")
    users = _read(generated_data, "users")
    py = funnel_table(payments, outcomes, users).set_index("platform").sort_index()
    sql = _sql(generated_data, "q01_funnel_conversion.sql").set_index("platform").sort_index()
    for col in ("failed_pending", "help_entries", "resolved_7d", "recovered_24h"):
        assert (py[col] == sql[col]).all(), f"funnel column {col} drifted: {py[col]} vs {sql[col]}"


def test_python_matches_sql_retention(generated_data):
    payments = _read(generated_data, "payments")
    outcomes = _read(generated_data, "outcomes")
    py = d30_retention(payments, outcomes).set_index("grp").sort_index()
    sql = _sql(generated_data, "q06_cohort_retention.sql").set_index("grp").sort_index()
    assert (py.cohort_users == sql.cohort_users).all()
    assert (py.d30_transacting == sql.d30_transacting).all()


def test_python_matches_sql_dau_mau(generated_data):
    app_events = _read(generated_data, "app_events")
    py = dau_mau(app_events)
    sql = _sql(generated_data, "q07_dau_mau.sql").iloc[0]
    assert abs(py["avg_dau"] - sql.avg_dau) <= 1
    assert py["mau"] == sql.mau
    assert abs(py["dau_mau_ratio"] - sql.dau_mau_ratio) < 1e-3


def test_python_matches_sql_frequency(generated_data):
    payments = _read(generated_data, "payments")
    outcomes = _read(generated_data, "outcomes")
    py = frequency_before_after(payments, outcomes)
    sql = _sql(generated_data, "q08_txn_frequency.sql").iloc[0]
    assert abs(py["avg_txns_before_failure"] - sql.avg_txns_before_failure) < 0.01
    assert abs(py["avg_txns_after_failure"] - sql.avg_txns_after_failure) < 0.01
