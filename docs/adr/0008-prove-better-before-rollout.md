# ADR 0008: How a change is proven better before full rollout
Status: accepted
Phase: 6   Commit: dd277cc

## Problem
A prompt, model or policy change that looks good on paper can win on cost and lose on
experience (Brief §2.1: "a cheaper model may raise escalations"). Shipping it to all
traffic and discovering the regression in production is the failure this project exists
to prevent. There must be a way to evaluate a change *before* it reaches everyone.

## Information and resources available
Phase 6 has the policy simulator that can replay identical conversations under different
policies (ADR 0007/0012), the SLO rules (ADR 0006), and the brief's release-gate
principles (Brief §9): a change ships to a canary, is compared on cost *and* quality, and
rolls back on a red guardrail. The A/B power/attribution machinery arrives in Phase 7.

## Constraints
1. R6: a replay is "under stated assumptions", never proof. Rules out calling the
   simulator a causal experiment.
2. R8/R14: the offline method must not pretend to be an online A/B test.
3. The method must reuse the same SLO rules (ADR 0006) so a policy is judged like a
   production change.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Ship and watch | deploy, then check dashboards | no up-front work | regression hits real users | rejected: the failure mode |
| Offline replay only | replay conversations under the new policy | cheap, no traffic risk | no counterfactual, no significance | **chosen for Phase 6** (first half) |
| Online A/B test | randomise users, measure significance | causal | needs traffic, power calc, attribution | Phase 7 (second half, completes this ADR) |

## Decision
The offline replay (`src/simulate/replay.py`) is the first gate: replay the same
conversations under the current and proposed policy, compare cost, resolution, escalation
and SLO status, and reject a policy that turns a guardrail red. It is explicitly
"under stated assumptions" (R6). Phase 7 adds the online half — power calculation, A/B
readout and holdout attribution — which completes this ADR.

## Where it lives
`src/simulate/replay.py` (`compare_policies`, `replay_under_policy`, `sensitivity_dispute_cutoff`),
`src/experiment/power.py` (`sample_size_two_proportions`), `src/experiment/readout.py`
(`experiment_readout`, `two_proportion_test`), `src/experiment/attribution.py`
(`attribute_nudge`), `config/policies.yaml`, `src/metrics/slo.py`.

## Consequences
Gets easier: a policy change can be triaged in seconds with no traffic risk. Gets harder:
the replay's conclusions are only as good as its effect parameters (`truncation_escalation_prob`),
so a sensitivity view is mandatory. We now depend on the simulation parameters being
documented as assumptions, not discoveries.

## Failure modes and error handling
A sensitivity view (`sensitivity_dispute_cutoff`) shows which assumption flips the
P1-vs-P2 ranking, so a conclusion that only holds for one parameter value is visible. The
replay never emits a "significant" claim — it emits a comparison table.

## Security and privacy
Replays synthetic data only (R1/R2); no PII.

## Scale and performance
The replay is a few vectorised passes over ~440k turns — seconds. At 100x volume the
first thing to break is the in-memory replay; it would move to a sampled cohort.

## Interview questions this answers
1. What is the difference between your offline replay and a real A/B test?
2. How do you know a simulated win isn't just an artefact of your assumptions?
3. What has to happen before a replayed policy is allowed to reach real users?
