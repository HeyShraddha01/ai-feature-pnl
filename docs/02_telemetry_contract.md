# 02 — Telemetry contract

Authoritative source: `config/event_taxonomy.yaml` (this doc is the human-readable
version; the YAML is what code loads). Source: Brief §4 Step 1 and §5.1. Where the v2
brief's §5.1 was unavailable, fields are **designed** and marked (see
`docs/decision_log.md`).

## What this contract is

A one-page agreement between the PM and the engineer on the minimum fields every event
must carry. The PM decides **what must be measurable**; the engineer decides **how it is
emitted**. It exists so that "cost per resolved outcome" is computable by anyone, from
the same fields, in any analytics tool — the join key (ADR 0001) and the success
definitions (ADR 0002) live here, and privacy (ADR 0003) is enforced at the schema level.

## The join key (ADR 0001)

Every cost event (`ai_turn`) and every value event (`outcome`) carries a `journey_id`.
The journey is the atomic unit of "one failed/pending payment and the help conversation
that followed it". Cost is attributed to the outcome of the **same** `journey_id`, which
is what turns "total spend" into "spend per result".

## Privacy rules (ADR 0003)

1. **No content.** No chat text, message bodies, or free text is logged.
2. **No identifiers.** No names, phone numbers, VPAs, or account numbers — only opaque
   synthetic ids (`user_id`, `journey_id`, `payment_id`).
3. **Amounts are bands.** Money appears only as `amount_band` (a small fixed set), never
   as an amount.
4. **Minimal attributes.** `platform` (android/ios) and `app_version` are kept; device
   ids, IPs, and precise location are not.

These are enforced by `tests/test_privacy.py` (Phase 2) and by config validation.

## Event list and tool mapping

| Event | What it is | Owner | GA4 / Firebase | Mixpanel | Amplitude |
|-------|------------|-------|----------------|----------|-----------|
| `app_session` | app foreground session | Analytics | `session_start` | `$mp_session_start` | `Session Start` |
| `payment_attempt` | one UPI payment attempt | Analytics | `upi_payment_attempt` | `Payment Attempt` | `Payment Attempt` |
| `help_entry` | user opens the AI assistant | PM | `upi_help_entry` | `Help Opened` | `Help Opened` |
| `ai_turn` | one AI model turn | Engineering | `ai_turn` | `AI Turn` | `AI Turn` |
| `outcome` | one help conversation's result | Analytics | `upi_help_outcome` | `Help Outcome` | `Help Outcome` |
| `nudge_sent` | a settle-nudge sent | PM | `settle_nudge` | `Nudge Sent` | `Nudge Sent` |
| `experiment_assignment` | user assigned to a variant | PM | `experiment_assignment` | `$experiment_started` | `Experiment Assignment` |
| `lending_application` | one merchant loan application | PM | `lending_application` | `Lending Application` | `Lending Application` |

## Field reference

`type` · `required` · allowed values · owner · why it exists. Full machine-readable copy
in `config/event_taxonomy.yaml`.

| Event | Field | Type | Req | Allowed values | Owner | Why it exists |
|-------|-------|------|-----|----------------|-------|---------------|
| app_session | user_id | id | ✓ | — | Eng | segment/cohort join |
| app_session | ts | timestamp | ✓ | — | Eng | DAU/MAU + retention windows |
| app_session | platform | enum | ✓ | android, ios | Analytics | platform cuts |
| payment_attempt | payment_id | id | ✓ | — | Eng | attempt key |
| payment_attempt | user_id | id | ✓ | — | Eng | segment join |
| payment_attempt | journey_id | id | ✓ | — | Eng | **join key** (ADR 0001) |
| payment_attempt | ts | timestamp | ✓ | — | Eng | ordering |
| payment_attempt | status | enum | ✓ | success, failed, pending | Analytics | top-of-funnel |
| payment_attempt | failure_reason_code | enum | ✗ | BANK_TIMEOUT, INSUFFICIENT_FUNDS, TECHNICAL_DECLINE, BENEFICIARY_NOT_FOUND, DAILY_LIMIT, OTHER | PM | explanation + intent (designed) |
| payment_attempt | amount_band | enum | ✓ | lt_100, 100_500, 500_2000, 2000_10000, gt_10000 | PM | banded value (R4) |
| payment_attempt | platform | enum | ✓ | android, ios | Analytics | drop-off cuts |
| payment_attempt | app_version | string | ✓ | — | Eng | release-gate cohorting |
| help_entry | user_id | id | ✓ | — | Eng | segment cuts |
| help_entry | journey_id | id | ✓ | — | Eng | join |
| help_entry | ts | timestamp | ✓ | — | Eng | failure→help time |
| help_entry | entry_source | enum | ✓ | failure_screen, pending_screen | PM | which surface |
| help_entry | intent | enum | ✗ | status_lookup, failure_explanation, dispute_money_lost, unclear_repeat | PM | policy routing (ADR 0007) |
| ai_turn | journey_id | id | ✓ | — | Eng | join to outcome |
| ai_turn | feature_id | string | ✓ | — | Eng | which feature |
| ai_turn | turn_number | int | ✓ | — | Eng | loops, length |
| ai_turn | intent | enum | ✓ | status_lookup, failure_explanation, dispute_money_lost, unclear_repeat | PM | tier routing, concentration |
| ai_turn | model_tier | enum | ✓ | small, mid, top | Eng | cost per tier |
| ai_turn | input_tokens | int | ✓ | — | Eng | cost |
| ai_turn | output_tokens | int | ✓ | — | Eng | cost |
| ai_turn | cached_tokens | int | ✓ | — | Eng | caching lever |
| ai_turn | cost_inr | float | ✓ | — | Finance | AI cost |
| ai_turn | latency_ms | int | ✓ | — | Eng | p95 guardrail |
| ai_turn | retry_count | int | ✓ | — | Eng | retry overhead |
| outcome | journey_id | id | ✓ | — | Eng | join |
| outcome | outcome | enum | ✓ | resolved, escalated, abandoned | PM | classification (ADR 0002) |
| outcome | recovered_24h | bool | ✓ | — | Analytics | A/B primary |
| outcome | repeat_contact_7d | bool | ✓ | — | Analytics | repeat-contact SLO |
| outcome | still_resolved_7d | bool | ✓ | — | Analytics | north-star resolution (ADR 0002) |
| nudge_sent | user_id | id | ✓ | — | Eng | holdout |
| nudge_sent | journey_id | id | ✓ | — | Eng | join to payment |
| nudge_sent | sent_ts | timestamp | ✓ | — | Eng | timing |
| nudge_sent | holdout_flag | bool | ✓ | — | PM | incremental lift |
| nudge_sent | opened | bool | ✓ | — | PM | open rate |
| experiment_assignment | user_id | id | ✓ | — | Eng | unit |
| experiment_assignment | experiment_id | string | ✓ | — | PM | which experiment |
| experiment_assignment | variant | enum | ✓ | control, treatment | PM | arm |
| experiment_assignment | ts | timestamp | ✓ | — | Eng | time |
| lending_application | merchant_id | id | ✓ | — | Eng | segment join |
| lending_application | started | bool | ✓ | — | PM | step |
| lending_application | completed | bool | ✓ | — | PM | step |
| lending_application | approved | bool | ✓ | — | PM | step (loan count) |
| lending_application | ticket_inr | float | ✓ | — | Finance | disbursal |
| lending_application | ai_check_cost_inr | float | ✓ | — | Finance | cost per approved loan |

## Data-quality rule

`journey_id` must be present and non-null on every `ai_turn` and `outcome` row (the
join is only as good as its key). This is the target of `tests/test_data_quality.py`
(≥99% coverage) and `sql/q11`.
