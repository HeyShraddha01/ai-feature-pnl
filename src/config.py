"""Shared config loading and validation (ADR 0009).

Responsibility: load and validate YAML config files from config/ and fail with an error
that names the offending key. Inputs: a config filename. Outputs: the parsed dict.
Every config is validated on load — required keys, types and ranges — so a bad key can
never silently become a default (ADR 0009).
"""
from __future__ import annotations

import pathlib

import yaml

CONFIG_DIR = pathlib.Path(__file__).resolve().parents[1] / "config"


class ConfigError(ValueError):
    """Raised when a config file is missing a key, has a bad type or an out-of-range value."""


def _read(name: str) -> dict:
    path = CONFIG_DIR / name
    if not path.exists():
        raise ConfigError(f"config file not found: {path.name}")
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise ConfigError(f"{path.name}: top level must be a mapping, got {type(data).__name__}")
    return data


def _require(data: dict, key: str, types: tuple, fname: str) -> None:
    if key not in data:
        raise ConfigError(f"{fname}: missing required key '{key}'")
    if not isinstance(data[key], types):
        raise ConfigError(f"{fname}: '{key}' must be {types}, got {type(data[key]).__name__}")


def _require_range(data: dict, key: str, low: float, high: float, fname: str) -> None:
    _require(data, key, (int, float), fname)
    if not (low <= data[key] <= high):
        raise ConfigError(f"{fname}: '{key}' = {data[key]} is outside [{low}, {high}]")


def _require_probability(data: dict, key: str, fname: str) -> None:
    _require_range(data, key, 0.0, 1.0, fname)


def load_assumptions() -> dict:
    """Load and validate config/assumptions.yaml."""
    fname = "assumptions.yaml"
    a = _read(fname)
    _require(a, "seed", (int,), fname)
    _require(a, "volume", (dict,), fname)
    for k in ("monthly_users", "monthly_payment_attempts"):
        _require(a["volume"], k, (int,), fname)
    for k in ("success_rate", "failed_rate_of_nonsuccess", "help_entry_rate"):
        _require_probability(a["volume"], k, fname)
    _require(a, "outcomes", (dict,), fname)
    for k in ("resolved_rate", "resolution_rate_7d", "escalation_rate", "abandonment_rate",
              "recovery_24h_control", "repeat_contact_rate_7d"):
        _require_probability(a["outcomes"], k, fname)
    _require(a, "model_tiers", (list,), fname)
    _require(a, "tokens_mean", (dict,), fname)
    for tier in a["model_tiers"]:
        if tier not in a["tokens_mean"]:
            raise ConfigError(f"{fname}: tokens_mean missing tier '{tier}'")
    _require(a, "support_costs", (dict,), fname)
    for k in ("human_cost_per_contact", "escalated_case_cost",
              "escalation_overhead_cost", "contact_propensity"):
        _require(a["support_costs"], k, (int, float), fname)
    if not (0.0 <= a["support_costs"]["contact_propensity"] <= 1.0):
        raise ConfigError(f"{fname}: support_costs.contact_propensity must be in [0, 1]")
    _require(a, "economics", (dict,), fname)
    _require(a["economics"], "fixed_tooling_cost", (int, float), fname)
    _require(a, "experiment", (dict,), fname)
    _require_probability(a["experiment"], "control_recovery", fname)
    _require_probability(a["experiment"], "treatment_recovery_lift", fname)
    _require(a, "lending_segments", (dict,), fname)
    _require(a, "lending_ai_check_cost_inr", (int, float), fname)
    for seg in a["lending_segments"].values():
        for k in ("merchants", "eligible_share", "completion_rate", "approval_rate", "ticket_inr"):
            if k not in seg:
                raise ConfigError(f"{fname}: lending segment missing '{k}'")
        _require_probability(seg, "eligible_share", fname)
        _require_probability(seg, "completion_rate", fname)
        _require_probability(seg, "approval_rate", fname)
    return a


def load_taxonomy() -> dict:
    """Load and validate config/event_taxonomy.yaml."""
    fname = "event_taxonomy.yaml"
    t = _read(fname)
    _require(t, "events", (dict,), fname)
    return t


def load_policies() -> dict:
    """Load and validate config/policies.yaml (Phase 6)."""
    fname = "policies.yaml"
    p = _read(fname)
    _require(p, "intents", (dict,), fname)
    _require(p, "simulation", (dict,), fname)
    sim = p["simulation"]
    _require(sim, "global_token_cap", (int, float), fname)
    _require(sim, "per_intent_token_cap", (dict,), fname)
    for intent in p["intents"]:
        if intent not in sim["per_intent_token_cap"]:
            raise ConfigError(f"{fname}: per_intent_token_cap missing intent '{intent}'")
    return p


def load_slos() -> dict:
    """Load and validate config/slos.yaml (Phase 6)."""
    fname = "slos.yaml"
    s = _read(fname)
    _require(s, "slos", (list,), fname)
    for slo in s["slos"]:
        for key in ("id", "name", "direction", "target"):
            if key not in slo:
                raise ConfigError(f"{fname}: SLO missing '{key}'")
        if slo["direction"] not in ("lower_is_better", "higher_is_better"):
            raise ConfigError(f"{fname}: SLO '{slo['id']}' has bad direction '{slo['direction']}'")
    return s
