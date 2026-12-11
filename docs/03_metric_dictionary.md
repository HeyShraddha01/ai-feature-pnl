# 03 — Metric dictionary

Source: Brief §6 (metric tree) and §7 (economic SLOs), plus the KPI scorecard groups
(Adoption, Experience, Business impact, Economics, Guardrails). Every metric below is
provably computable from `config/event_taxonomy.yaml` — the proof table is at the end.
North star: **net margin per AI feature per month**.

## A. Adoption

| Metric | Formula | Numerator | Denominator | Grain | JD line served |
|--------|---------|-----------|-------------|-------|----------------|
| Help entry rate | help_entry ÷ failed+pending attempts | `help_entry` rows | `payment_attempt` with `status ∈ {failed, pending}` | per period | conversion, drop-offs |
| Conversation start rate | journeys with ≥1 turn ÷ help_entry | distinct `ai_turn.journey_id` | `help_entry` rows | per period | activation, drop-offs |
| Assistant DAU | distinct users with ≥1 AI turn/day | distinct `user_id` (via `journey_id`) | — | per day | DAU/MAU |
| Assistant MAU | distinct users with ≥1 AI turn/month | distinct `user_id` (via `journey_id`) | — | per month | DAU/MAU |
| Assistant DAU/MAU | DAU ÷ MAU | DAU | MAU | per month | DAU/MAU, stickiness |
| Help activation | users with ≥1 resolved journey ÷ help users | distinct `user_id` with `outcome=resolved` | distinct `user_id` with `help_entry` | per month | activation |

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
| 24h recovery rate | recovered ÷ help conversations | `recovered_24h = true` | distinct `journey_id` with `help_entry` | per month | A/B primary, growth |
| D30 transacting retention (help) | D30 actives ÷ cohort | users transacting 30d later | matched help cohort | cohort | retention, cohorts |
| D30 transacting retention (matched non-help) | D30 actives ÷ cohort | users transacting 30d later | matched non-help cohort | cohort | retention (assumed effect — see note) |
| Transaction frequency Δ | post-failure freq ÷ pre-failure freq | payment_attempt post-failure | payment_attempt pre-failure | per user | frequency |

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
| Help entry rate | `payment_attempt.status`, `help_entry.journey_id` | no |
| Conversation start rate | `help_entry.journey_id`, `ai_turn.journey_id` | help_entry ⋈ ai_turn |
| Assistant DAU / MAU / DAU:MAU | `ai_turn.journey_id`, `ai_turn` → `help_entry.user_id` | ai_turn ⋈ help_entry |
| Help activation | `help_entry.user_id`, `outcome.outcome` | help_entry ⋈ outcome |
| Resolution rate | `outcome.still_resolved_7d` | no |
| Escalation / abandonment rate | `outcome.outcome` | no |
| Repeat-contact rate | `outcome.repeat_contact_7d`, `outcome.outcome` | no |
| p95 latency | `ai_turn.latency_ms` | no |
| 24h recovery rate | `outcome.recovered_24h` | no |
| D30 retention (help vs non-help) | `payment_attempt.ts`, `payment_attempt.user_id` | self-join over time |
| Transaction frequency Δ | `payment_attempt.ts`, `payment_attempt.user_id` | no |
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
  users self-select and observational data cannot prove causality (Brief §14). The
  dictionary records it as a metric to *display*, not a result to *claim*.
- **Cost per resolved outcome ≈ ₹21.8** is the worked-example anchor: ₹12,00,000 total
  AI cost ÷ 55,000 resolved outcomes (Brief §6).
- All numbers shown downstream carry the label **"Synthetic, illustrative"** (R3) and are
  "under stated assumptions" (R6).
