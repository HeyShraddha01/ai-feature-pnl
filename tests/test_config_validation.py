"""Config validation: taxonomy schema and the no-PII rule (ADR 0003, ADR 0009).

Asserts config/event_taxonomy.yaml is well-formed (every event and property declares
type/required/owner/reason) and contains no PII-shaped field. Extended as more config
files land (assumptions, policies, slos).
"""
from __future__ import annotations

import pathlib

import yaml

CONFIG_DIR = pathlib.Path(__file__).resolve().parents[1] / "config"

# Field names that would indicate PII or stored content (R4 / ADR 0003).
PII_PATTERNS = ("name", "phone", "mobile", "vpa", "account", "chat", "message", "email", "text", "content")

REQUIRED_EVENT_KEYS = {"owner", "description", "tool_names", "properties"}
REQUIRED_PROP_KEYS = {"type", "required", "owner", "reason"}
TYPES = {"id", "string", "int", "float", "bool", "enum", "timestamp"}


def _load_taxonomy() -> dict:
    path = CONFIG_DIR / "event_taxonomy.yaml"
    assert path.exists(), f"missing config: {path.name}"
    data = yaml.safe_load(path.read_text())
    assert isinstance(data, dict) and "events" in data, "taxonomy must have an `events` map"
    return data


def test_taxonomy_events_declare_required_keys():
    events = _load_taxonomy()["events"]
    for event_name, event in events.items():
        missing = REQUIRED_EVENT_KEYS - set(event)
        assert not missing, f"event {event_name!r} missing keys: {sorted(missing)}"


def test_taxonomy_properties_declare_schema():
    events = _load_taxonomy()["events"]
    for event_name, event in events.items():
        for prop_name, prop in event["properties"].items():
            missing = REQUIRED_PROP_KEYS - set(prop)
            assert not missing, f"{event_name}.{prop_name} missing keys: {sorted(missing)}"
            assert prop["type"] in TYPES, f"{event_name}.{prop_name} has bad type {prop['type']!r}"
            if prop["type"] == "enum":
                assert isinstance(prop.get("allowed"), list) and prop["allowed"], (
                    f"{event_name}.{prop_name} is enum but missing `allowed`"
                )


def test_no_pii_field_names_in_taxonomy():
    events = _load_taxonomy()["events"]
    for event_name, event in events.items():
        for prop_name in event["properties"]:
            assert not any(p in prop_name.lower() for p in PII_PATTERNS), (
                f"{event_name}.{prop_name} looks like a PII/content field (R4)"
            )


def test_payment_amounts_are_banded_only():
    # R4: a user's payment value may appear only as a band. Business figures named
    # `cost_inr` / `ticket_inr` / `ai_check_cost_inr` are costs/tickets, not the user's
    # payment amount, and are legitimate raw numbers (they feed the P&L, Brief §6).
    events = _load_taxonomy()["events"]
    for event_name, event in events.items():
        for prop_name, prop in event["properties"].items():
            if "amount" in prop_name:
                assert prop_name == "amount_band" and prop["type"] == "enum", (
                    f"{event_name}.{prop_name} exposes a raw amount; only amount_band (enum) is allowed (R4)"
                )
