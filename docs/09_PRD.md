# 09 — PRD (Product Requirements Document)

> **Synthetic, illustrative.** Success metrics below match `docs/03_metric_dictionary.md`
> exactly (ADR 0011).

## Background

AI features on UPI payment screens have a real cost but no direct fee revenue. The
product is the *AI Feature P&L* — a decision layer that shows whether each AI feature is
worth what it costs and keeps it inside agreed economic limits (Brief §1).

## Goals

1. Make every AI feature's cost, outcome, value and margin visible and joinable.
2. Let the PM set economic SLOs and let engineering enforce them with guardrails.
3. Prove a change is better *before* full rollout (replay + A/B).

## Success metrics (match the metric dictionary)

| Group | Metric | Target |
|-------|--------|--------|
| Economics | Cost per resolved outcome | ≈ ₹21.8 (SLO ≤ ₹25) |
| Economics | Net margin | > ₹0 (worked example ₹21L) |
| Experience | Resolution rate (7-day) | ≥ 55% (SLO) |
| Experience | Repeat-contact rate | ≤ 12% (SLO) |
| Guardrails | Share capped (loop/token) | ≤ 3% (SLO) |
| Guardrails | Wrong-tier simple intents | ~8% → 0% after routing |

## User stories (with acceptance criteria) — v2 §13.2

1. **User whose payment failed** — *As a user whose payment failed, I want to know if
   money left my account and how to get it back, so that I stop worrying.*
   - AC: debit status and refund timeline are answered within 3 s (p95), in plain
     language, with no jargon.

2. **User** — *As a user, I want a safe one-tap retry, so that I do not pay twice.*
   - AC: the retry button is hidden until the debit status is known; a retry never
     duplicates a payment.

3. **Product manager** — *As a PM, I want each AI call to carry a journey_id, so that I
   can join cost to outcome.*
   - AC: `journey_id` is present on ≥99% of AI events (checked by `sql/q11`).

4. **Support lead** — *As a support lead, I want loops handed to a human after three
   same-intent turns, so that users are not stuck in a loop.*
   - AC: a loop is detected and handed off; repeat-contact rate stays ≤ 12%.

## Out of scope

Real traffic, auth, cloud services, and a PII vault (R8). The prototype is a supporting
demo; all data is synthetic (R1/R3).
