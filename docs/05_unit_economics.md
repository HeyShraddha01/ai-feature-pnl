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
| Escalated-case cost | conversations × escalation rate × case cost | ₹37,50,000 |
| Fixed tooling cost | `economics.fixed_tooling_cost` | ₹1,00,000 |
| **Net margin (full view)** | value − AI cost − escalation − fixed | **−₹17,50,000** |
| **Net margin (simple view, no escalation)** | value − AI cost | **₹21,00,000** |

## Simple view vs full view

The Brief §7.2 worked example is the **simple view**: ₹12,00,000 cost, ₹33,00,000 value,
₹21,00,000 net margin — escalation is **not counted**. The brief's own step "join cost to
outcome … resolved, recovered, escalated, abandoned or repeat contact" (v2 §6 step 3)
implies escalation is real and must be counted somewhere. This section shows both.

| View | What it counts | Net margin |
|------|----------------|------------|
| **Simple** (Brief §7.2 worked example) | value − AI cost | **+₹21,00,000** |
| **Full** | value − AI cost − escalation − fixed | **−₹17,50,000** |

The full view is negative because 25% of conversations escalate, and an escalated case
costs ₹150 (a dispute needing a senior agent plus investigation — see ADR 0004,
`TODO(source)`). The full view is shown in the code (`src/metrics/pnl.py::pnl_table`),
the workbook (`P&L` sheet, `Net margin (with escalation)`) and the dashboard (Feature
P&L tab), **even though it is negative** — hiding it would be exactly the "synthetic data
proves its own conclusion" risk the brief names.

### What would make the full view positive?

Holding volume, ₹12/conversation cost and ₹1,00,000 fixed cost:

- **Resolution rate would need ~84%** (today 55%): `r ≥ (12 + 0.25·150 + 1) / 60 ≈ 0.84`.
- **Escalation rate would need ≤ ~13%** (today 25%): `e ≤ (0.55·60 − 12 − 1) / 150 ≈ 0.13`.
- **Escalated-case cost would need ≤ ₹80** (today ₹150): `x ≤ (33 − 12 − 1) / 0.25`.
- **Cost per conversation cannot fix it** — the break-even cost is negative (−₹5.5), so no
  positive cost makes the full view break even at current resolution and escalation.

The lever with the highest margin-per-effort is **escalation reduction** (loop detection
and handoff, ADR 0012), not cost cutting.

## Break-even (simple view)

Contribution per conversation (simple view) = resolution rate × ₹60 − ₹12 = ₹21. At
₹1,00,000 fixed tooling cost, break-even is ₹1,00,000 ÷ ₹21 ≈ 4,800 conversations —
well below the 100,000 actual volume, so the simple view covers fixed cost comfortably.
(The full view has no break-even volume because its contribution is negative.)

## Sensitivity (tornado)

See the `Sensitivity` sheet. The three levers from Brief §7.2:

1. **Resolution rate ±10pp** — a 10-point drop (55% → 45%) roughly halves the value and
   can flip the margin.
2. **Cost per conversation ±30%** — ₹12 → ₹15.6 moves margin by ~₹3.6L.
3. **Retention value ₹0 → ₹5/user** — the D30 lift monetised; at ₹0 the retention line
   contributes nothing (the honest default, since the lift is assumed), at ₹5/user it
   adds ₹5L.

The largest swing is resolution rate, so the A/B test (Phase 7) must measure 24h
recovery as primary — cost and retention are second-order.
