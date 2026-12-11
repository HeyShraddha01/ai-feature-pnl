# ADR 0002: What counts as success (outcome definitions and time windows)
Status: accepted
Phase: 1   Commit: <hash, filled in after commit>

## Problem
"Resolved" sounds objective but is not: a user can be marked resolved in the moment and
then contact support again the next day because the answer was wrong. Without fixed
outcome definitions and time windows, the P&L would reward cheap-but-wrong answers, and
the north-star metric (net margin) would count value that never materialised.

## Information and resources available
The brief defines the value side as "resolution rate (still resolved after 7 days)",
escalation, repeat-contact, and abandonment (Brief §6), and describes joining cost "to
what happened next: resolved, escalated, abandoned, or contacted again within 7 days"
(Brief §4 Step 3). The 24-hour recovery figure (≈30%) is used later as the A/B primary
metric. No data exists yet; these are definitions.

## Constraints
1. A success metric must be measurable from telemetry alone (no human annotation in the
   steady state). Rules out "customer satisfaction" as the primary.
2. Payments have a settlement/refund cycle, so "done" cannot be judged at the moment the
   conversation ends. Rules out "resolved immediately" as the success criterion.
3. The metric must be stable enough to power a monthly P&L and an A/B test. Rules out
   windows too short to observe recovery (minutes) or too long to act on (months).
4. R6: definitions must not overstate causality — they are operational, not causal.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Resolved at conversation end | outcome = resolved at close | simple, immediate | ignores post-hoc repeat contact | rejected: rewards wrong answers |
| Still resolved after 7 days | resolved now **and** no repeat contact within 7 days | catches "didn't stick" | needs 7 days of lookback | **chosen** as the north-star resolution metric |
| 30-day resolution | longer window | more conservative | delays every report and experiment readout | rejected: too slow to act on |
| 24-hour recovery | payment recovered within 24h of help | fast, ties to money | only meaningful where a payment can be retried | **chosen** as the A/B primary (not the P&L metric) |

## Decision
The primary outcome is `outcome ∈ {resolved, escalated, abandoned}`, and **success is
"resolved and still resolved after 7 days"** (`still_resolved_7d`), the north-star
resolution metric. Two time windows are fixed: **24 hours** for recovery (the A/B
primary) and **7 days** for both repeat-contact and still-resolved. Escalation and
abandonment are tracked as their own outcomes, not as silent failures.

## Where it lives
`config/event_taxonomy.yaml` (`outcome.outcome`, `recovered_24h`,
`repeat_contact_7d`, `still_resolved_7d`), `docs/03_metric_dictionary.md` (Experience
and Business impact tables).

## Consequences
Gets easier: value is counted only when it sticks, so the P&L cannot be gamed by
cheap-but-wrong answers. Gets harder: every report needs a 7-day lookback, which the
generator and SQL must both respect. We now depend on the 7-day window being applied
consistently everywhere (the cross-check in ADR 0005 exists partly for this).

## Failure modes and error handling
A journey with no `outcome` row (orphan `ai_turn`) must not be silently counted as
resolved or dropped from the cost side. The data-quality check flags orphan turns so
cost is never understated. If `still_resolved_7d` is missing, the metric treats it as
unresolved (fail-closed) rather than guessing.

## Security and privacy
Definitions only; no data touched. The boolean outcome flags avoid storing any content
about *why* a user came back (privacy by design, ADR 0003).

## Scale and performance
7-day lookback is a single windowed join over `outcome`; at 100x volume it is a
bounded-window query, not a full-table scan per row.

## Interview questions this answers
1. Why is "resolved at conversation end" not good enough as your success metric?
2. Why 7 days and not 30?
3. How do you stop a cheap model from gaming the resolution metric?
