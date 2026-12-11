# ADR 0003: What is and is not logged (privacy in the event schema)
Status: accepted
Phase: 1   Commit: 8c5ff61

> **v2 note (commit f07bccf):** v2 §5.1 expanded the taxonomy to 13 object-action events
> and added user properties (`user_segment`, `language`, `city_tier`). The privacy rules
> are unchanged: ids are opaque, amounts are banded (`amount_band`), no free text.

## Problem
A payment-failure assistant sees sensitive data: who paid whom, how much, and what the
user said. If the telemetry contract logs chat text, names, phone numbers, VPAs or
account numbers, the analytics that powers the P&L becomes a liability under India's
Digital Personal Data Protection Act, 2023, and a breach waiting to happen. The schema
must make the analytics useful while making the sensitive data structurally impossible
to store.

## Information and resources available
The brief states the principle directly: "No chat text is stored, which is better for
privacy" (Brief §6 Step 1) and cites the DPDP Act, 2023 (Brief §17). R4 in the build
prompt hard-codes the rule. We also know which downstream metrics must still work (all
of `docs/03_metric_dictionary.md`), so privacy cannot be achieved by simply deleting
fields the metrics need.

## Constraints
1. R4: no chat text, names, phone numbers, VPAs or account numbers; amounts only as
   bands. Rules out logging raw conversation or raw amount.
2. The metrics in ADR 0002 (resolution, recovery, repeat contact) must remain
   computable. Rules out dropping outcomes entirely.
3. The cost side needs token counts and cost, not content. Rules out logging prompts.
4. R8 (minimal infra): privacy by schema design, not by an external masking service.
5. R14: the schema must be enforceable by a test, not just by convention.

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Log everything, mask later | store raw then redact at query time | simplest to build | breach surface is permanent; masking can fail | rejected: privacy is not a query-time filter |
| Drop all identifiers | no user_id/journey_id | safest | breaks every join (ADR 0001) and segment cut | rejected: kills the P&L |
| Schema with opaque ids + bands + no content | synthetic ids, `amount_band`, enums for intents/outcomes, no free text | metrics work; PII is structurally absent | slightly less flexible than raw | **chosen** |
| External PII vault + reference tokens | store tokens, resolve via vault | industry standard at scale | needs a vault service (R8 forbids) | rejected for the prototype; noted as the production path |

## Decision
The event schema stores only opaque synthetic ids, enums, booleans, timestamps, token
counts, latency and banded amounts. There is **no free-text field** anywhere: chat
content, names, phones, VPAs and account numbers are structurally absent, and money
appears only as `amount_band` from a fixed set. The rule is enforced by
`tests/test_privacy.py` (no column matching name/phone/vpa/account/chat/message; amounts
banded), so a future field that regresses fails the build.

## Where it lives
`config/event_taxonomy.yaml` (schema + the "Privacy rules" header comment),
`docs/02_telemetry_contract.md` (§ Privacy rules), `tests/test_privacy.py` (Phase 2).

## Consequences
Gets easier: DPDP Act alignment is a property of the schema, not a process; compliance
questions answer themselves. Gets harder: any future need for raw content (e.g. answer
auditing) must route through an out-of-band, separately-governed audit sample — which
is exactly what the "wrong-answer rate on audited samples" guardrail anticipates. We now
depend on `amount_band` being coarse enough that no metric needs a raw amount.

## Failure modes and error handling
The enforcement test runs in CI and fails on any column whose name matches the PII
patterns; it also fails if an amount field is not banded. A false negative (a PII field
with an innocuous name) is possible but the review is cheap: the field list is short and
visible in one YAML file.

## Security and privacy
This ADR *is* the privacy control. No real data is ever used (R1/R2), and the synthetic
data carries the same shape so the privacy properties of the real schema are exercised
by every generated dataset.

## Scale and performance
At production scale this schema would add a PII vault and a separate audited sample
store (rejected here for R8). The banded/enum schema itself is more compact and faster
to aggregate than raw text, so it scales better than the alternatives.

## Interview questions this answers
1. Why band amounts instead of storing the exact value?
2. What would you do if the wrong-answer audit genuinely needed to see the raw answer?
3. How do you prove to a reviewer that no PII is logged?
