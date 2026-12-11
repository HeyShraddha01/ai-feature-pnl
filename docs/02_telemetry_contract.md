# 02 — Telemetry contract

Authoritative source: `config/event_taxonomy.yaml` (this doc is the human-readable
version; the YAML is what code loads). Source: v2 Brief §5.1.

## What this contract is

A one-page agreement between the PM and the engineer on the minimum fields every event
must carry. The PM decides **what must be measurable**; the engineer decides **how it is
emitted**. It exists so that "cost per resolved outcome" is computable by anyone, from
the same fields, in any analytics tool — the join key (ADR 0001) and the success
definitions (ADR 0002) live here, and privacy (ADR 0003) is enforced at the schema level.

## The join key (ADR 0001)

Every cost event (`ai_turn`) and every value event (`payment_success`, `txn_completed`)
carries a `journey_id`. The journey is the atomic unit of "one failed/pending payment and
the help conversation that followed it". Cost is attributed to the outcome of the **same**
`journey_id`, which is what turns "total spend" into "spend per result".

## Privacy rules (ADR 0003)

1. **No content.** No chat text, message bodies, or free text is logged.
2. **No identifiers.** No names, phone numbers, VPAs, or account numbers — only opaque
   synthetic ids (`user_id`, `journey_id`, `payment_id`).
3. **Amounts are bands.** Money appears only as `amount_band` (a small fixed set), never
   as an amount.
4. **Minimal attributes.** `platform` (android/ios) and `app_version` are kept; device
   ids, IPs, and precise location are not.

Enforced by `tests/test_privacy.py`, `tests/test_config_validation.py`, and
`tests/test_data_quality.py`.

## Event list and tool mapping (v2 §5.1)

Object-action naming. Full property schema lives in `config/event_taxonomy.yaml`.

| Event | What it is | Owner | GA4 / Firebase | Mixpanel | Amplitude |
|-------|------------|-------|----------------|----------|-----------|
| `payment_failed` | a UPI payment attempt failed | Analytics | `upi_payment_failed` | `Payment Failed` | `Payment Failed` |
| `payment_pending` | a UPI payment is pending (unsettled) | Analytics | `upi_payment_pending` | `Payment Pending` | `Payment Pending` |
| `help_entry_tapped` | user opened the assistant | PM | `help_entry_tapped` | `Help Opened` | `Help Opened` |
| `ai_conversation_started` | help session's first AI turn | Engineering | `ai_conversation_started` | `AI Conversation Started` | `AI Conversation Started` |
| `ai_turn` | one AI model turn (cost side) | Engineering | `ai_turn` | `AI Turn` | `AI Turn` |
| `ai_answer_shown` | a usable answer was rendered | Engineering | `ai_answer_shown` | `AI Answer Shown` | `AI Answer Shown` |
| `retry_tapped` | user tapped one-tap safe retry | PM | `retry_tapped` | `Retry Tapped` | `Retry Tapped` |
| `refund_timeline_viewed` | user viewed refund timeline | PM | `refund_timeline_viewed` | `Refund Timeline Viewed` | `Refund Timeline Viewed` |
| `escalated_to_agent` | handed to a human agent | PM | `escalated_to_agent` | `Escalated to Agent` | `Escalated to Agent` |
| `payment_success` | a failed/pending payment succeeded | Analytics | `upi_payment_success` | `Payment Success` | `Payment Success` |
| `txn_completed` | any transaction completed (retention) | Analytics | `txn_completed` | `Transaction Completed` | `Transaction Completed` |
| `csat_submitted` | user rated the conversation | PM | `csat_submitted` | `CSAT Submitted` | `CSAT Submitted` |
| `complaint_raised` | user raised a complaint | Risk | `complaint_raised` | `Complaint Raised` | `Complaint Raised` |

User-level properties (v2 §5.1): `user_segment` (new / returning / power), `tenure_band`,
`platform`, `app_version`, `language`, `city_tier`.

## The cost side (`ai_turn`)

`ai_turn` carries the fields the P&L needs: `feature_id`, `intent`, `model_tier`,
`input_tokens`, `output_tokens`, `cached_tokens`, `cost_inr`, `latency_ms`,
`retry_count`. These are the minimum fields every AI call must log (v2 §5.1, the
"minimum fields every AI call must log" rule). `intent` routes the call to a guardrail
policy (ADR 0007/0012); `model_tier` lets us see wrong-tier spend (q05).

## The value side (`payment_success`, `txn_completed`)

`payment_success` carries `days_since_failure`, which separates 24 h recovery from D7/D30
retention; `txn_completed` is the retention numerator. `outcome`-style resolution
(resolved / escalated / abandoned) and `still_resolved_7d` are stored per-journey in the
data model (v2 §14) and feed the resolution SLO.

## Data-quality rule

`journey_id` must be present and non-null on every `ai_turn` (the join is only as good
as its key). This is the target of `tests/test_data_quality.py` (≥99% coverage) and
`sql/q11`.
