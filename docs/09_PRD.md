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

## User stories (with acceptance criteria)

1. **First-time UPI user** — *As a first-time user on a low-end phone, I want a
   plain-language explanation of why my payment failed and confirmation my money is
   safe, so I don't have to guess.*
   - AC: failure-explanation intent returns a plain-language answer; resolution rate for
     this intent holds within the SLO.

2. **Regular user** — *As a regular UPI user, I want the assistant to resolve my failed
   payment in as few turns as possible, so I can retry or move on.*
   - AC: status-lookup conversations are served by the small model and resolve in ≤ 3
     turns before handoff.

3. **Analyst** — *As an analyst, I want journey_id present on ≥99% of AI events and every
   journey to have an outcome, so the per-journey P&L is trustworthy.*
   - AC: `sql/q11` reports ≥99% coverage and 100% outcome match.

4. **Product manager** — *As a PM, I want to replay any guardrail policy and see its
   cost/resolution/SLO impact, so I ship only changes that keep us inside the SLOs.*
   - AC: the simulator produces a P0/P1/P2 comparison and a sensitivity view; a policy
     that turns a guardrail red is not shipped.

## Out of scope

Real traffic, auth, cloud services, and a PII vault (R8). The prototype is a supporting
demo; all data is synthetic (R1/R3).
