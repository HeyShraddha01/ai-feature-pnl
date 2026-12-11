# ADR 0014: The dashboard is a one-look story with progressive disclosure
Status: accepted
Phase: followup-2 (Part B)   Commit: (filled after Part E rewrite)

## Problem
A hiring manager opens the dashboard with no context and ~30 seconds of attention. The
old layout opened on tabs ("Funnel", "Retention", "P&L"…), so the first screen was a
table of numbers with no conclusion. A busy reader must already know what to look for to
get anything out of it. The project's story — "the funnel leaks before the first answer,
and the feature is roughly break-even" — was buried three clicks deep.

## Information and resources available
Widely used product-analytics and data-storytelling practice (pyramid principle, action
titles, one North Star with guardrails, progressive disclosure, annotated charts) is
documented publicly; the dashboard already has every metric it needs (ADR 0011, ADR
0013) and a RICE-ranked roadmap (ADR 0011, v2 §13.3).

## Constraints
1. The conclusion must be visible on one laptop screen without scrolling (the "30-second
   read"). Rules out a long single page.
2. R3/R6: every number is labelled synthetic and assumed effects are tagged. Rules out
   presenting the planted A/B effect or the assumed retention lift as findings.
3. R11/R12: Screen 1 must render in under 5 s on a cold start of the cloud app. Rules
   out computing everything eagerly on import.
4. Accessibility: colour alone must not carry meaning (icons + text alongside colour).

## Options considered
| Option | How it works | Pros | Cons | Why rejected / chosen |
|--------|--------------|------|------|-----------------------|
| Tabs-first (status quo) | open on "Funnel" tab | each view is self-contained | conclusion buried; reader must know the question | rejected: fails the 30-second test |
| One long page | everything top-to-bottom | nothing hidden | no conclusion-first; overwhelming; slow | rejected: violates progressive disclosure |
| Story-first with detail tabs | verdict + KPI strip + hero charts above the fold, tabs below | answers first, detail on demand | more code to keep coherent | **chosen** |

## Decision
Screen 1 (default) is a one-screen story: a neutral banner, a **generated verdict
sentence** (a function of the computed numbers, never hard-coded), a five-card KPI strip
(recovery, D30 retention with an "assumed" tag, cost per resolved, incremental net
margin, SLO health with icons+text), a two-column row (the funnel with its biggest
drop-off annotated; cost-by-intent with the loop share highlighted), the top three RICE
items each tied to the number that motivates it, and a footer. Seven detail tabs below
are each named as a question, in story order. `app/theme.py` holds one colour-blind-safe
palette (accent for the point, grey for context, red only for an SLO breach);
`app/narrative.py` holds all verdict/narrative text as functions of metrics, tested.
No pie charts, no 3D, no dual axes; every chart has an action title and labelled units.

## Where it lives
`app/dashboard.py` (`_screen1_view`, detail tabs), `app/narrative.py`
(`compute_screen1`, `verdict`), `app/theme.py`, `.streamlit/config.toml`,
`tests/test_narrative.py`.

## Consequences
Gets easier: the first impression is the conclusion, and every sentence traces to a
computed number (a reviewer can change an input and watch the verdict change). Gets
harder: Screen 1 and the tabs share the same cached metrics, so the narrative must stay
consistent with the detail views; a new metric that belongs above the fold must also be
added to `compute_screen1` and its test.

## Failure modes and error handling
If a metric needed by the verdict is missing, `compute_screen1` raises (fail loud).
`tests/test_narrative.py` asserts the verdict changes when an input changes, so a
hard-coded sentence is caught.

## Security and privacy
No new data; the dashboard reads only synthetic Parquet (ADR 0003).

## Scale and performance
Data generation and the Screen-1 computation are `st.cache_data`; the cold start is
measured in Part F and must be under 5 s.

## Interview questions this answers
1. Why does the first screen open with a sentence instead of a chart?
2. How do you keep the "one accent colour" rule from hiding an SLO breach?
3. How would you prove the verdict isn't hard-coded?
