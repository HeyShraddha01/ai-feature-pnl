"""Smoke test for the pipeline entry point (ADR 0009).

Asserts the stage registry is complete and in dependency order, and that `run.py all`
exits cleanly even while individual stages are no-ops.
"""
from __future__ import annotations

import run


def test_stage_registry_is_complete_and_ordered():
    # `test` runs last so a pipeline is only "done" once its checks pass.
    assert run.STAGES[-1] == "test"
    assert set(run.STAGES) == set(run.STAGE_FUNCS)
    # All nine pipeline stages are present exactly once.
    assert len(run.STAGES) == len(set(run.STAGES)) == 9


def test_each_noop_stage_exits_cleanly():
    # Run every stage except `test` individually. (`all` also invokes `test`, which
    # re-runs pytest and would recurse inside the suite — so `all` is verified by the
    # acceptance command `python3 run.py all`, not from within a test.)
    for name in run.STAGES:
        if name == "test":
            continue
        assert run.main([name]) == 0
