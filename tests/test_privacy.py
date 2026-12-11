"""Privacy: no PII columns and amounts are banded (R4, ADR 0003)."""
from __future__ import annotations

import pandas as pd

# Personal-data field patterns (R4). Deliberately precise so legitimate analytics
# columns like `event_name` (the GA4-style event type) are not flagged.
PII_PATTERNS = ("phone", "mobile", "vpa", "account", "chat", "message", "email", "address", "content")
PERSON_NAME_PATTERNS = ("first_name", "last_name", "full_name", "user_name", "customer_name",
                        "merchant_name", "beneficiary_name", "display_name")


def _is_pii(col: str) -> bool:
    c = col.lower()
    if c == "name":
        return True
    return any(p in c for p in PII_PATTERNS) or any(p in c for p in PERSON_NAME_PATTERNS)


def _columns(directory) -> dict[str, list[str]]:
    return {p.name: list(pd.read_parquet(p).columns) for p in directory.glob("*.parquet")}


def test_no_pii_column_names(generated_data):
    for table, cols in _columns(generated_data).items():
        for col in cols:
            assert not _is_pii(col), f"{table}.{col} looks like a PII/content field (R4)"


def test_payment_amount_is_banded(generated_data):
    payments = pd.read_parquet(generated_data / "payments.parquet")
    # The user's payment value exists only as a band; there is no raw amount column.
    assert "amount_band" in payments.columns
    assert not any("amount" in c and c != "amount_band" for c in payments.columns), (
        "a raw amount column exists; only amount_band is allowed (R4)"
    )
    # Bands are strings from a fixed set, not free-form values.
    assert payments.amount_band.dtype == object
    assert set(payments.amount_band.unique()).issubset(
        {"lt_100", "100_500", "500_2000", "2000_10000", "gt_10000"}
    )


def test_no_free_text_in_ai_events(generated_data):
    ai = pd.read_parquet(generated_data / "ai_events.parquet")
    # The AI turn table stores intent/tier enums and counts, never content.
    assert set(ai.intent.unique()).issubset(
        {"status_lookup", "failure_explanation", "dispute_money_lost", "unclear_repeat"}
    )
    assert set(ai.model_tier.unique()).issubset({"small", "mid", "top"})
