# Assumptions readme

Every synthetic number in `config/assumptions.yaml`, why its value is plausible, and
where a public benchmark should be cited before using it for real. All figures are
**synthetic and illustrative** (R1/R3); `TODO(source)` marks places where the brief's
sources (Brief §17) should be read before citing. Nothing here is real or company data.

## Volume

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| Failed/pending screens / month | 400,000 | A scaled monthly figure for a large UPI consumer app; chosen to make the worked example (100k conversations) round | `TODO(source)`: industry UPI decline-rate benchmarks |
| Help entry rate | 25% | Mid-range support deflection: most users retry or leave, a quarter ask for help | `TODO(source)`: public support-containment benchmarks |
| Success rate | 20% | Illustrative attempt-mix so the funnel has a clear top | designed (no source claimed) |

## Cost side

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| Avg AI cost / conversation | ≈ ₹12 | Multiple turns × tiered token pricing, calibrated to the brief's ₹12,00,000 / 100,000 | Brief §7.2 worked example |
| Token price / 1k (small / mid / top) | ₹0.5 / ₹3.9 / ₹12 | Small ≈ cheap local model; mid ≈ hosted mid-tier; top ≈ frontier-model pricing in INR | `TODO(source)`: provider pricing pages (Anthropic/OpenAI/AWS Bedrock) |
| Cached-token discount | 10% of input price | Prompt caching is materially cheaper than fresh input | `TODO(source)`: provider caching docs |
| Retry rate / overhead | 5% / +0.5× | A minority of calls retry on timeout, re-billing | designed |

## Outcome side

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| Resolved (conversation end) | 60% | A working assistant resolves most status/failure queries | designed |
| Still resolved after 7 days | 55% | 5% of resolutions come back within 7 days (repeat contact) | Brief §7.2 (55,000 / 100,000) |
| Escalated / abandoned | 25% / 15% | Disputes and money-loss cases go to a human; some users give up | designed |
| 24h recovery (control) | 30% | About a third of failed payments recover within a day even without help | Brief §11.2 baseline (A/B) |

## Value side

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| Human handling cost avoided | ₹60 / resolution | Illustrative per-contact support cost | `TODO(source)`: public CX cost-per-contact benchmarks |
| Escalated-case cost | ₹150 / case | A human dispute case costs more than a self-service resolution | designed |

## Retention (assumed, not discovered)

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| D30 transacting retention, matched non-help | 30% | Plausible monthly transacting base | designed |
| D30 retention lift for help users | +2pp | A **config value**, documented as assumed (R6/R14) — help users self-select, so the gap is not causal | none claimed |

## Concentration and model fit

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| Top 10% of conversations drive cost | 35–45% | A looping/dispute tail dominates cost even when blended cost looks fine (Brief §2.1) | emerges from the turn distribution; checked by `test_calibration.py` |
| Simple intents served by top tier | 8% | In the "no policy" baseline some status lookups hit the expensive model | Brief §7.2 note; checked by `test_calibration.py` |

## Lending (Brief §12)

| Assumption | Value | Why plausible | Source to verify |
|-----------|-------|---------------|------------------|
| Three segments (approved loans) | 8,000 / 4,500 / 1,680 | Brief §12 segment sizing | Brief §12 |
| Disbursal | ₹120 cr / ₹90 cr / ₹42 cr | ticket × approved | Brief §12 |
| AI cost / approved loan | ₹100 / ₹67 / ₹143 | document-checking cost per segment | Brief §12 |

## Honesty notes

- Every number traces to `assumptions.yaml` (R5); nothing is hard-coded in code.
- Simulation/experiment outputs are "under stated assumptions", never proven results (R6).
- The retention lift is the only effect **assumed** (not discovered); it is the obvious
  interview challenge, answered here rather than hidden (R14).
