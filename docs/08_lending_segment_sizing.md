# 08 — Lending segment sizing

> **Synthetic, illustrative.** Segment sizes are the v2 Brief §12 figures; risk sign-off
> is explicitly owned by lending and bank risk teams, not product.

## Formula (v2 §12)

```
applications       = merchants × eligible_share
approved_loans     = applications × completion_rate × approval_rate
disbursal          = approved_loans × ticket_inr
ai_check_cost      = applications × ₹20   (flat per-application cost)
ai_cost_per_loan   = ai_check_cost / approved_loans
```

## Three segments (v2 §12)

| Segment | Merchants | Eligible | Complete | Approve | Approved | Disbursal | AI cost / loan |
|---------|-----------|----------|----------|---------|----------|-----------|----------------|
| General and kirana stores | 200,000 | 20% | 40% | 50% | **8,000** | **₹120 cr** | **₹100** |
| Pharmacies | 50,000 | 30% | 50% | 60% | **4,500** | **₹90 cr** | **₹67** |
| Restaurants | 80,000 | 15% | 35% | 40% | **1,680** | **₹42 cr** | **₹143** |

## Sensitivity

`run.py sizing` writes `outputs/lending_sizing.csv` and `outputs/lending_sensitivity.csv`.
Scaling eligibility and approval rate by 0.8–1.2× shows that total approved loans move
roughly linearly with each lever; approval rate is the more sensitive of the two because
it multiplies *after* the completion step.

## Recommendation

The **biggest** segment by disbursal is *general and kirana stores* (₹120 cr). But the
**most capital-efficient** is *pharmacies* (₹3,000 disbursal per ₹1 of AI check cost, vs
₹1,500 for the biggest). **"Biggest" and "best next" are different questions** — if the
goal is capital efficiency per AI rupee, pharmacies is the better expansion target; if
the goal is absolute disbursal, kirana is. Risk sign-off for eligibility and approval
criteria is owned by the lending and bank risk teams, not product.
