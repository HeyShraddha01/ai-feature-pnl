# ADR 0012: Per-intent policy table and tiered routing (supersedes ADR 0007)
Status: accepted
Phase: 6   Commit: 134933c

## Commit and evidence note (follow-up)

ADR 0007 (the global cap) and this ADR 0012 (the per-intent policy) were committed
together in `134933c`, not in separate commits. Section 3.4 asked for the two commits to
be separate; this note records the gap rather than rewriting history.

The evidence for the global cap's limit is the P0/P1/P2 simulation output
(`outputs/policy_comparison.csv`, reproduced by `run.py simulate`), on identical
conversations:

| Policy | AI cost | Cost/resolved | Resolution | Share capped |
|--------|---------|---------------|------------|--------------|
| P0 (no guardrails) | ₹12.1 L | ₹21.97 | 55.0% (green) | 0% (green) |
| P1 (global cap) | ₹7.2 L | ₹14.54 | **49.3% (red)** | **24.2% (red)** |
| P2 (per-intent) | ₹7.5 L | ₹14.60 | 51.5% (amber) | 17.5% (red, improved) |

P1 cuts cost but flips both the resolution SLO and the share-capped SLO to red — that is
the global cap's limit. P2 keeps the cost saving while lifting resolution back to amber;
the remaining red share-capped is the loop-detection/handoff work (v2 §13.3 #2) rather
than a token cap.

## Problem
The global cap (ADR 0007) cuts cost but truncates dispute conversations mid-answer:
57.5% of disputes get capped and dispute resolution collapses to 37%. A single limit
cannot serve four intents with very different needs (a status lookup needs one cheap
turn; a money-lost dispute needs a thorough, top-tier answer).

## Information and resources available
The brief's policy table (Brief §10) already specifies per-intent model tier, guardrail
and handoff. The simulator (ADR 0008) can replay the same conversations under any
policy, so the improvement can be compared against the global cap on identical data.

## Constraints
1. The policy must be PM-owned, editable as data (Brief §10). Rules out hard-coding in
   the replay.
2. R5: every cap/routing parameter lives in `config/policies.yaml`. No magic numbers.
3. R14: the improvement must be shown by simulation output on the same data.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Keep the global cap | one cap for all | simple | cuts disputes (ADR 0007 limit) | rejected: shown to fail |
| Per-intent caps only | different cap per intent, no routing | protects disputes | still wastes 8% of simple intents on the top tier | rejected: incomplete |
| Per-intent caps + tiered routing | cap per intent; route simple intents to the small model; loop-detect unclear/repeat | matches Brief §10; protects disputes; fixes the wrong-tier waste | more rows to own | **chosen** |

## Decision
Each intent gets its own token cap and model tier in `config/policies.yaml`: status
lookups route to the small model (fixing the ~8% wrong-tier waste), disputes keep the
top tier with a higher cap (8000 tokens, so they are not truncated), and unclear/repeat
is loop-detected. The simulation shows this restores dispute resolution (54.4% vs 36.6%)
while still cutting cost, and keeps the resolution SLO off red. ADR 0007 is superseded.

## Where it lives
`config/policies.yaml` (`intents`, `simulation.per_intent_token_cap`,
`simulation.top_to_small_cost_ratio`), `src/simulate/replay.py` (policy "P2"),
`tests/test_simulation.py`.

## Consequences
Gets easier: the cost-versus-experience trade-off is now a table a PM can edit and see
replayed, rather than a code change. Gets harder: someone must own the table and keep it
consistent with the intent taxonomy (ADR 0003). We now depend on the per-intent caps
being revisited as intent mix shifts.

## Failure modes and error handling
A cap too low for an intent shows up in the simulation as a spike in that intent's
escalation and a red "share capped" SLO — the replay is the feedback loop, so a bad
policy is visible before rollout.

## Security and privacy
Policy rows are routing/cap rules; no PII. Audit sampling (dispute) is noted as a
requirement but does not store content (ADR 0003).

## Scale and performance
Routing and per-intent caps are a map lookup per turn — negligible at any volume; the
policy table is evaluated per turn, so it scales with traffic, not with policy count.

## Interview questions this answers
1. Why does the dispute intent get a *higher* cap than the global one?
2. Who edits the policy table, and how do you know a change is safe before shipping?
3. How did per-intent routing fix the 8% wrong-tier waste from the baseline?
