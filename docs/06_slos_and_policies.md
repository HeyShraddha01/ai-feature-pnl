# 06 — SLOs and guardrail policies

> **Synthetic, illustrative.** SLO thresholds are placeholders (Brief §9 (illustrative, own design));
> sources to justify them are `TODO(source)` in `docs/assumptions_readme.md`.

## Economic SLOs (config/slos.yaml)

| SLO | Target | Green | Amber | Red |
|-----|--------|-------|-------|-----|
| Cost per resolved issue | ≤ ₹25 | ≤ 25 | 25–28.75 | > 28.75 |
| Resolution rate (7-day) | ≥ 55% | ≥ 55% | 50–55% | < 50% |
| Repeat-contact rate | ≤ 12% | ≤ 12% | 12–15% | > 15% |
| Share capped (loop/token) | ≤ 3% | ≤ 3% | 3–5% | > 5% |
| p95 latency | ≤ 3000 ms | ≤ 3000 | 3000–4500 | > 4500 |

Status is computed by `status_for_slo` (ADR 0006) from the same rules for the base data
and for every simulated policy, so a policy is judged exactly like a production change.

## Guardrail policy table (config/policies.yaml)

The PM owns this table (Brief §10); engineering implements and reports compliance.

| Intent | Model tier | Guardrail | Handoff rule |
|--------|-----------|-----------|--------------|
| status_lookup | small | cache reuse, short context | human after 3 unresolved turns |
| failure_explanation | mid | token cap per conversation | human if user disputes the answer |
| dispute_money_lost | top | strict cap, answer audit sampling | always offer human option |
| unclear_repeat | mid | loop detection on repeated turns | human on first detected loop |

The table is the cost-versus-experience trade-off made explicit: a dispute gets the
expensive model and a *higher* cap because a wrong answer on money-lost has real
consequences; a status lookup gets the cheap model because it does not.

## How the pieces connect

1. The **simulation** (ADR 0008) replays the same conversations under a policy.
2. The **SLO rules** (ADR 0006) colour the resulting metrics red/amber/green.
3. A policy that turns any guardrail red does not ship (Brief §11.1 release gate).
