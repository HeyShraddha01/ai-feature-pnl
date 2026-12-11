# ADR 0007: One global token cap for every intent (simple version)
Status: superseded by ADR 0012
Phase: 6   Commit: <hash, filled in after commit>

## Problem
AI cost has a long tail (ADR 0010/q03: the top 10% drive ~42% of cost). To bound that
cost, some conversations must be capped. The simplest way to enforce a cap is one global
token limit for every conversation, regardless of what the user asked.

## Information and resources available
The brief's policy table (Brief §10) already distinguishes four intents with different
guardrails, and the cost concentration is demonstrated (q03/q05). The policy simulator
does not exist yet, so the effect of a cap has to be modelled from config parameters.

## Constraints
1. R8/R11: the first cap should be the simplest thing that bounds cost. Rules out a
   per-intent table as the *starting* point.
2. R14: the limit of a global cap must be shown by simulation output, not asserted.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| No cap (P0) | let every conversation run | zero work | cost unbounded, tail unmanaged | rejected: the problem |
| One global token cap (P1) | same cap for every intent + loop detection | simplest, cuts cost | cuts off complex intents mid-answer | **chosen first** (simple version) |
| Per-intent policy (P2) | caps/routing per intent from a PM-owned table | matches Brief §10 | more structure to own | deferred to ADR 0012 (improved) |

## Decision
The first version applies one global token cap (3000 tokens) plus loop detection to
every intent. The simulation shows it cuts cost ~40% but truncates dispute conversations
(57.5% capped, resolution collapses from 55% to 37%) and pushes the resolution SLO red.
This limit is demonstrated by `tests/test_simulation.py::test_global_cap_cuts_dispute_mid_answer`.

## Where it lives
`config/policies.yaml` (`simulation.global_token_cap`), `src/simulate/replay.py`
(policy "P1"), `tests/test_simulation.py`.

## Consequences
Gets easier: one knob bounds cost. Gets harder: a dispute user whose answer is cut off
mid-explanation escalates — the cost saved shows up as human cost and a worse
experience. We now depend on a single cap being able to serve four very different intents,
which it cannot.

## Failure modes and error handling
The cap silently truncates answers — there is no error, just a degraded outcome, which is
exactly why the simulation exists to expose it. The "share capped" SLO goes red (24%),
flagging that the cap is too aggressive.

## Security and privacy
Caps touch token counts, not content (ADR 0003).

## Scale and performance
A global cap is trivial to enforce at any volume; its failure is not technical but
experiential.

## Interview questions this answers
1. Why did you start with a single global cap?
2. What broke when you applied it, and how did you know?
3. Who should own the cap per intent — and why not engineering?
