# 08 — Lending segment sizing

> **Synthetic, illustrative.** Segment sizes are the Brief §12 figures; risk sign-off is
> explicitly owned by lending and bank risk teams, not product.

## Formula

```
applications_started = eligible_merchants × start_rate
approved_loans        = applications_started × approval_rate
disbursal             = approved_loans × ticket_inr
ai_cost_per_approved  = (applications_started × ai_check_cost_inr) / approved_loans
```

## Three segments (Brief §12)

| Segment | Eligible | Started | Approved | Disbursal | AI cost / approved |
|---------|----------|---------|----------|-----------|--------------------|
| Active high-volume merchants | 40,000 | 20,000 | **8,000** | **₹120 cr** | **₹100** |
| Established mid-volume merchants | 30,000 | 15,000 | **4,500** | **₹90 cr** | **₹67** |
| New and small merchants | 16,800 | 8,400 | **1,680** | **₹42 cr** | **₹143** |

## Sensitivity

`run.py sizing` writes `outputs/lending_sizing.csv` and `outputs/lending_sensitivity.csv`.
Scaling eligibility and approval rate by 0.8–1.2× shows that total approved loans move
roughly linearly with each lever; approval rate is the more sensitive of the two because
it multiplies *after* the start funnel.

## Recommendation

The **biggest** segment by disbursal is *active high-volume merchants* (₹120 cr). But the
**most capital-efficient** is *established mid-volume merchants* (₹2,985 disbursal per ₹1
of AI check cost, vs ₹1,500 for the biggest). **"Biggest" and "best next" are different
questions** — if the goal is capital efficiency per AI rupee, the mid-volume segment is
the better expansion target; if the goal is absolute disbursal, the high-volume segment
is. Risk sign-off for eligibility and approval criteria is owned by the lending and bank
risk teams, not product.
