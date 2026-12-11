"""SLO boundary values map to the right colour (ADR 0006, Brief §9 rules)."""
from __future__ import annotations

from src.config import load_slos
from src.metrics.slo import status_for_slo


def _slo(slos, sid):
    return next(s for s in slos["slos"] if s["id"] == sid)


def test_lower_is_better_boundaries():
    slos = load_slos()
    cost = _slo(slos, "cost_per_resolved")
    assert status_for_slo(cost, 25.0) == "green"
    assert status_for_slo(cost, 26.0) == "amber"
    assert status_for_slo(cost, 30.0) == "red"


def test_higher_is_better_boundaries():
    slos = load_slos()
    res = _slo(slos, "resolution_rate_7d")
    assert status_for_slo(res, 0.56) == "green"
    assert status_for_slo(res, 0.52) == "amber"
    assert status_for_slo(res, 0.48) == "red"


def test_repeat_contact_boundaries():
    slos = load_slos()
    rc = _slo(slos, "repeat_contact_rate")
    assert status_for_slo(rc, 0.12) == "green"
    assert status_for_slo(rc, 0.14) == "amber"
    assert status_for_slo(rc, 0.16) == "red"
