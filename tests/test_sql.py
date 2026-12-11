"""SQL analysis pack runs end-to-end and reproduces the key figures (Phase 3)."""
from __future__ import annotations

import pathlib

from run import duckdb_connection

SQL_DIR = pathlib.Path(__file__).resolve().parents[1] / "sql"


def _run(con, name):
    return con.execute((SQL_DIR / name).read_text()).df()


def test_all_queries_run(generated_data):
    con = duckdb_connection(data_dir=str(generated_data))
    for path in sorted(SQL_DIR.glob("q*.sql")):
        df = con.execute(path.read_text()).df()
        assert len(df) >= 1, f"{path.name} returned no rows"


def test_no_select_star_in_final_output():
    # The build prompt requires no `SELECT *` in the final output of any query.
    for path in SQL_DIR.glob("q*.sql"):
        sql = path.read_text()
        body = sql.split("-- Grain:", 1)[-1]  # after the header comment
        assert "SELECT *" not in body, f"{path.name} uses SELECT * in the final output"


def test_q02_cost_per_resolved(generated_data):
    df = _run(duckdb_connection(data_dir=str(generated_data)), "q02_cost_per_resolved.sql")
    assert abs(df.cost_per_resolved_inr[0] - 21.8) / 21.8 <= 0.05, df


def test_q11_data_quality(generated_data):
    df = _run(duckdb_connection(data_dir=str(generated_data)), "q11_data_quality.sql")
    assert df.journey_id_coverage_pct[0] >= 99.0, df
    assert df.outcome_match_pct[0] >= 99.0, df
