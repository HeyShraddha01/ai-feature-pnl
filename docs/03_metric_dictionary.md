# 03 — Metric dictionary

Source: v2 Brief §5.2 (metric dictionary), §7 (metric tree / KPI scorecard) and §9
(economic SLOs), plus the scorecard groups (Adoption, Experience, Business impact,
Economics, Guardrails). Every metric below is provably computable from
`config/event_taxonomy.yaml` (the telemetry layer, v2 §5.1) and the data model (v2 §14);
the proof table is at the end. North star: **net margin per AI feature per month**.

## A. Adoption

| Metric | Formula | Numerator | Denominator | Grain | JD line served |
|--------|---------|-----------|-------------|-------|----------------|
| Help entry rate | help_entry_tapped ÷ failure+pending screens | `help_entry_tapped` rows | `payment_failed` + `payment_pending` rows | per period | conversion, drop-offs |
| Conversation start rate | ai_conversation_started ÷ help_entry_tapped | distinct `ai_conversation_started.journey_id` | `help_entry_tapped` rows | per period | activation, drop-offs |
| Assistant DAU | distinct users with ≥1 AI turn/day | distinct `user_id` (via `journey_id`) | — | per day | DAU/MAU |
| Assistant MAU | distinct users with ≥1 AI turn/month | distinct `user_id` (via `journey_id`) | — | per month | DAU/MAU |
| Assistant DAU/MAU | DAU ÷ MAU | DAU | MAU | per month | DAU/MAU, stickiness |
| Activation (24 h) | users whose payment succeeds within 24 h of first help ÷ help users | distinct `user_id` with `payment_success` within 24 h | distinct `user_id` with `help_entry_tapped` | per month | activation |

## B. Experience

| Metric | Formula | Numerator | Denominator | Grain | JD line |
|--------|---------|-----------|-------------|-------|---------|
| Resolution rate (7-day) | still_resolved ÷ conversations | `still_resolved_7d = true` | distinct `journey_id` with ≥1 `ai_turn` | per month | resolution, north-star input |
| Escalation rate | escalated ÷ conversations | `outcome = escalated` | distinct `journey_id` with ≥1 `ai_turn` | per month | customer experience |
| Abandonment rate | abandoned ÷ conversations | `outcome = abandoned` | distinct `journey_id` with ≥1 `ai_turn` | per month | drop-offs |
| Repeat-contact rate | repeat ÷ resolved | `repeat_contact_7d = true` | `outcome = resolved` | per month | quality, SLO |
| p95 latency | percentile(0.95, latency_ms) | — | — | per month | latency guardrail |

## C. Business impact

| Metric | Formula | Numerator | Denominator | Grain | JD line |
|--------|---------|-----------|-------------|-------|---------|
| 24h recovery rate | payment_success within 24 h ÷ help conversations | `payment_success.days_since_failure <= 1` | distinct `journey_id` with `help_entry_tapped` | per month | A/B primary, growth |
| D7 transacting retention (help vs non-help) | D7 actives ÷ cohort | `txn_completed.days_since_failure <= 7` | matched cohort | cohort | retention, cohorts |
| D30 transacting retention (help vs non-help) | D30 actives ÷ cohort | `txn_completed.days_since_failure <= 30` | matched cohort | cohort | retention, cohorts (assumed effect — see note) |
| Transaction frequency Δ | post-failure freq ÷ pre-failure freq | `txn_completed` post-failure | `txn_completed` pre-failure | per user | frequency |

## D. Economics

| Metric | Formula | Numerator | Denominator | Grain | JD line |
|--------|---------|-----------|-------------|-------|---------|
| Total AI cost | Σ cost_inr | `ai_turn.cost_inr` | — | per month per feature | AI cost |
| Cost per resolved outcome | AI cost ÷ resolved | Σ `cost_inr` | `still_resolved_7d = true` | per month per feature | unit economics (target ≈ ₹21.8) |
| Value created | resolved × human cost avoided | `still_resolved_7d` × `human_cost_per_contact` | — | per month per feature | value side |
| Escalated-case cost | escalated × escalated cost | `escalated` × `escalated_case_cost` | — | per month per feature | value side (net of escalation) |
| Net margin | value − AI cost − escalation cost | (value − AI − escalation) | — | per month per feature | **north star** |
| Break-even volume | fixed cost ÷ (value − cost per outcome) | `fixed_tooling_cost` ÷ (`value_per_outcome` − `cost_per_outcome`) | — | per feature | finance collaboration |

## E. Guardrails

| Metric | Formula | Numerator | Denominator | Grain | JD line |
|--------|---------|-----------|-------------|-------|---------|
| Share capped (loop/token) | capped ÷ conversations | conversations hit cap/loop | distinct journeys | per month | guardrail (≤3% target) |
| Wrong-answer rate | wrong ÷ audited sample | wrong answers in audit | audited sample | per audit | quality guardrail |
| Complaint rate (duplicate-debit) | complaints ÷ resolutions | duplicate-debit complaints | `still_resolved_7d = true` | per month | quality guardrail |
| Simple intents on top tier | top-tier simple turns ÷ simple turns | `intent=status_lookup ∧ model_tier=top` | `intent=status_lookup` | per month | cost efficiency (~8% baseline) |

## Proof: every metric computable from the taxonomy

| Metric | Reads these taxonomy fields | Requires join? |
|--------|------------------------------|----------------|
| Help entry rate | `payment_failed`/`payment_pending.journey_id`, `help_entry_tapped.journey_id` | no |
| Conversation start rate | `help_entry_tapped.journey_id`, `ai_conversation_started.journey_id` | help_entry_tapped ⋈ ai_conversation_started |
| Assistant DAU / MAU / DAU:MAU | `ai_conversation_started.journey_id`, `journey → user_id` | ai_conversation_started ⋈ payments |
| Activation (24 h) | `payment_success.user_id`, `payment_success.days_since_failure` | help_entry_tapped ⋈ payment_success |
| Resolution rate | `outcome.still_resolved_7d` | no |
| Escalation / abandonment rate | `outcome.outcome` | no |
| Repeat-contact rate | `outcome.repeat_contact_7d`, `outcome.outcome` | no |
| p95 latency | `ai_turn.latency_ms` | no |
| 24h recovery rate | `payment_success.days_since_failure` | no |
| D7/D30 retention (help vs non-help) | `txn_completed.user_id`, `txn_completed.days_since_failure` | self-join over time |
| Transaction frequency Δ | `txn_completed.user_id`, `txn_completed.ts` | no |
| Total AI cost / cost per resolved | `ai_turn.cost_inr`, `outcome.still_resolved_7d` | ai_turn ⋈ outcome |
| Value created / escalation cost / margin | `outcome.still_resolved_7d`, `outcome.outcome`, `support_costs.*` | outcome ⋈ support_costs (month) |
| Break-even volume | `ai_turn.cost_inr`, `outcome.still_resolved_7d`, `support_costs.*`, `assumptions.fixed_tooling_cost` | as margin |
| Share capped | `ai_turn.retry_count`, `ai_turn.turn_number`, policy caps | no |
| Wrong-answer rate | audit sample (external annotation), `ai_turn.model_tier` | no |
| Complaint rate | `outcome.still_resolved_7d`, complaints log | outcome ⋈ complaints |
| Simple intents on top tier | `ai_turn.intent`, `ai_turn.model_tier` | no |

**No PII.** Every field used above is an opaque id, an enum, a boolean, a timestamp, a
token count, a latency, or a banded amount — no names, phones, VPAs, account numbers, or
chat text (ADR 0003).

## Notes and framing

- **Retention is assumed, not discovered.** The D30 retention gap between help and
  matched non-help users is a **config value** in `assumptions.yaml` (R5), because help
  users self-select and observational data cannot prove causality (Brief §20). The
  dictionary records it as a metric to *display*, not a result to *claim*.
- **D7 retention is specified but not simulated.** The synthetic generator models a
  30-day follow-up window (`txn_completed.days_since_failure ≤ 30`); a D7 window is in
  the dictionary for completeness (v2 §5.2) but has no rows in the synthetic data.
- **Cost per resolved outcome ≈ ₹21.8** is the worked-example anchor: ₹12,00,000 total
  AI cost ÷ 55,000 resolved outcomes (Brief §7.2).
- All numbers shown downstream carry the label **"Synthetic, illustrative"** (R3) and are
  "under stated assumptions" (R6).
