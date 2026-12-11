# 05 — Unit economics

> **Synthetic, illustrative.** Numbers below are computed from the synthetic dataset
> and the Brief §7.2 worked example. The Excel model lives in `outputs/unit_economics.xlsx`
> with live formulas (edit an Inputs cell and the P&L recalculates).

## The P&L model (incremental vs a no-AI baseline — ADR 0013)

| Line | Formula | Value (worked example) |
|------|---------|------------------------|
| Conversations / month | volume | 100,000 |
| Total AI cost | conversations × avg cost | ₹12,00,000 |
| Resolved & still-resolved (7d) | conversations × resolution rate | 55,000 |
| Cost per resolved outcome | AI cost ÷ resolved | ≈ ₹21.8 |
| Value created (avoided) | resolved × **contact_propensity** × ₹60 | ₹19,80,000 |
| Escalation overhead | conversations × escalation rate × **overhead** | ₹7,50,000 |
| Fixed tooling cost | `economics.fixed_tooling_cost` | ₹1,00,000 |
| **Net margin (incremental)** | value − AI cost − overhead − fixed | **−₹70,000** |
| **Net margin (simple view, no escalation)** | value (propensity = 1) − AI cost | **₹21,00,000** |

## Simple view vs full view

The Brief §7.2 worked example is the **simple view**: ₹12,00,000 cost, ₹33,00,000 value
(propensity = 1), ₹21,00,000 net margin — escalation is **not counted**. The full view is
the **incremental** P&L versus a no-AI baseline:

- **Value** = `resolved × contact_propensity × ₹60`. Not every resolved user would have
  called support; `contact_propensity` (default 0.6) is that share. `TODO(source)`.
- **Escalation** = `conversations × escalation_rate × escalation_overhead_cost`. The
  full `escalated_case_cost` (₹150) exists in *both* worlds (without the AI, escalated
  cases reach a human anyway), so it cancels; only the **overhead** — extra handling time
  after a failed AI attempt (₹30, ~20% of ₹150) — is charged. `TODO(source)`.

| View | What it counts | Net margin |
|------|----------------|------------|
| **Simple** (Brief §7.2 worked example) | value (propensity = 1) − AI cost | **+₹21,00,000** |
| **Full (incremental)** | value (propensity = 0.6) − AI cost − escalation overhead − fixed | **−₹70,000** |

Both views are shown in the code (`src/metrics/pnl.py::unit_model` / `baseline_model`),
the workbook (a **No-AI baseline** sheet shows the two worlds side by side) and the
dashboard. At the defaults the feature is **roughly break-even** — which is the honest
answer, not a tuned one.

### No-AI baseline (both worlds side by side)

| Line | No-AI baseline | With AI |
|------|----------------|---------|
| Human handling — simple contacts | resolved × 0.6 × ₹60 = ₹19.8 L | — |
| Human handling — escalated cases | escalated × ₹150 = ₹37.5 L | escalated × ₹150 = ₹37.5 L |
| Escalation overhead | — | escalated × ₹30 = ₹7.5 L |
| AI cost | — | ₹12 L |
| Fixed tooling | — | ₹1 L |
| **Total** | **₹57.3 L** | **₹58.0 L** |
| **Net saving** | | **−₹0.7 L** |

### What would make the full view positive?

Holding volume, ₹12/conversation cost and ₹1,00,000 fixed cost:

- **Contact propensity needs ≥ ~62%** (today 0.6): `p ≥ (12 + 0.25·30 + 1) / 33 ≈ 0.62`.
- **Escalation overhead needs ≤ ~₹27** (today ₹30): `o ≤ (0.55·0.6·60 − 12 − 1) / 0.25 ≈ 27.2`.
- **Break-even volume** at defaults ≈ **333,000** conversations (vs 100,000 today).

The lever with the most margin-per-effort is **escalation reduction** (loop detection
and handoff, ADR 0012), which lowers both the escalation rate and the overhead.

## Break-even (simple view)

Contribution per conversation (simple view) = resolution rate × ₹60 − ₹12 = ₹21. At
₹1,00,000 fixed tooling cost, break-even is ₹1,00,000 ÷ ₹21 ≈ 4,800 conversations —
well below the 100,000 actual volume.

## Sensitivity (tornado)

See the `Sensitivity` sheet. Levers from Brief §7.2 plus the two new ADR 0013 parameters:

1. **Resolution rate ±10pp** — a 10-point drop (55% → 45%) roughly halves the value and
   can flip the margin.
2. **Cost per conversation ±30%** — ₹12 → ₹15.6 moves margin by ~₹3.6L.
3. **Contact propensity 0.3 → 1.0** — the value side ranges from ₹9.9L (propensity 0.3)
   to ₹33L (propensity 1.0); this is the largest single swing.
4. **Escalation overhead ₹0 → ₹60** — the escalation term ranges from ₹0 to ₹15L.

The largest swing is the contact-propensity assumption, which is exactly why the
counterfactual (ADR 0013) must be measured, not asserted.
