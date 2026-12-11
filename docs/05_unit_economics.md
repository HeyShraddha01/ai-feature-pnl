# 05 — Unit economics

> **Synthetic, illustrative.** Numbers below are computed from the synthetic dataset
> and the Brief §7.2 worked example. The Excel model lives in `outputs/unit_economics.xlsx`
> with live formulas (edit an Inputs cell and the P&L recalculates).

## The P&L model

| Line | Formula | Value (worked example) |
|------|---------|------------------------|
| Conversations / month | volume | 100,000 |
| Total AI cost | conversations × avg cost | ₹12,00,000 |
| Resolved & still-resolved (7d) | conversations × resolution rate | 55,000 |
| Cost per resolved outcome | AI cost ÷ resolved | ≈ ₹21.8 |
| Value created | resolved × human cost avoided | ₹33,00,000 |
| Escalated-case cost | conversations × escalation rate × case cost | ₹15,00,000 |
| **Net margin (with escalation)** | value − AI cost − escalation − fixed | ≈ ₹5,90,000 |
| **Net margin (worked example, no escalation)** | value − AI cost | **₹21,00,000** |
| Break-even volume | fixed cost ÷ contribution/conversation | ≈ 16,700 |

The gap between the two margin rows is the point: the Brief §7.2 headline of ₹21,00,000
**ignores escalation**; counting it (25% escalate × ₹60) cuts the margin to ≈ ₹5.9L. The
P&L sheet shows both, so a finance partner can see the honest number.

## Break-even

Contribution per conversation = resolution rate × ₹60 − ₹12 − escalation rate × ₹60
= 0.55 × 60 − 12 − 0.25 × 60 = ₹6. At ₹1,00,000 fixed tooling cost, break-even is
₹1,00,000 ÷ ₹6 ≈ 16,700 conversations — well below the 100,000 actual volume, so the
feature covers its fixed cost at current volume.

## Sensitivity (tornado)

See the `Sensitivity` sheet. The three levers from Brief §7.2:

1. **Resolution rate ±10pp** — a 10-point drop (55% → 45%) roughly halves the value and
   can flip the margin.
2. **Cost per conversation ±30%** — ₹12 → ₹15.6 moves margin by ~₹3.6L.
3. **Retention value ₹0 → ₹5/user** — the D30 lift monetised; at ₹0 the retention line
   contributes nothing (the honest default, since the lift is assumed), at ₹5/user it
   adds ₹5L.

The largest swing is resolution rate, so the A/B test (Phase 7) must measure resolution
(24h recovery) as primary — cost and retention are second-order.
