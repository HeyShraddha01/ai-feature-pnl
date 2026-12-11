# 09 — BRD (Business Requirements Document)

> **Synthetic, illustrative.** One page. Numbers from Phase 5 (unit economics) and
> Phase 8 (lending sizing). Nothing here is real or company data.

## Problem

A fintech puts an AI assistant on the failed/pending UPI payment screen. Every
conversation has a real cost, but UPI carries no direct fee revenue to cover it. Today
finance sees the AI invoice, product sees usage, and nobody joins the two — so the
feature cannot be judged as a business.

## Opportunity

Turn AI spend into spend-per-result: join each conversation's cost to its outcome,
compute a per-feature P&L, set economic SLOs, and enforce them with runtime guardrails.
The anchor use case is a payment-failure and dispute assistant; the secondary is AI
document checking in merchant lending onboarding.

## Business case (Phase 5)

| Line | Value |
|------|-------|
| Conversations / month | 100,000 |
| Total AI cost | ₹12,00,000 |
| Resolved & still-resolved (7d) | 55,000 |
| Cost per resolved outcome | ≈ ₹21.8 |
| Value created (₹60 / resolution) | ₹33,00,000 |
| Net margin (worked example, no escalation) | **₹21,00,000** |
| Net margin (with escalation) | ≈ ₹5,90,000 |
| Break-even volume | ≈ 16,700 conversations |

The feature is net-positive: it covers its fixed cost at ~17% of current volume. The gap
between the two margin rows is escalation, which the sensitivity analysis exposes.

## Lending upside (Phase 8)

Three merchant segments size to 8,000 / 4,500 / 1,680 approved loans and ₹120 cr /
₹90 cr / ₹42 cr disbursal. The mid-volume segment is the most capital-efficient
(₹2,985 disbursal per ₹1 of AI check cost), making it the recommended next expansion —
subject to lending and bank risk sign-off.

## Decision requested

Approve building the AI Feature P&L (telemetry → analytics → guardrails → experiment →
dashboard) with the payment funnel as the first surface.
