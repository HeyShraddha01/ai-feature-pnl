# 01 — Problem, personas and journey

> **Synthetic, illustrative.** Every number here is invented and illustrative; nothing
> describes any real company or system. Source: Brief §1–§3 and §14 (ground rules). The
> 7-step journey and personas are **designed** from the brief's principles (the v2
> brief's §4 was not available — see `docs/decision_log.md`).

## 1. Problem statement

When a fintech puts AI into a customer journey — an assistant that explains failed UPI
payments — every conversation has a real cost. UPI carries no direct fee revenue to
cover that cost, so the AI feature must justify itself through support cost avoided,
higher completion, retention, or conversion into revenue products such as lending.
Today **finance sees the AI invoice, product sees usage, and nobody joins the two**.

**Anchor use case (hypothetical):** an AI assistant on the failed/pending UPI payment
screen. **Secondary use case (hypothetical):** AI document checking in merchant lending
onboarding.

The product this portfolio builds — *AI Feature P&L* — gives every AI feature its own
profit and loss (volume, cost, outcome, value, margin, quality), then lets the PM set
economic SLOs and engineering enforce them with runtime guardrails. It has an insight
half (the P&L) and an action half (the guardrails).

## 2. Personas (3)

| Persona | Who they are | Behaviour on a failed payment | What they need |
|---------|--------------|-------------------------------|----------------|
| **First-time UPI user** | New to UPI, low-end Android phone, low data budget, unfamiliar with banking flows | Highest anxiety ("did my money go?") — most likely to open help and most likely to abandon | Plain-language confirmation, a clear "money is safe" answer, minimal taps |
| **Regular user** | Uses UPI daily for small payments, comfortable, speed-oriented | Retries once, then either moves on or opens help only if the amount matters | Fast resolution, no repeated questions, the payment retried or refunded |
| **Power user / small merchant** | High transaction frequency, often larger amounts, uses UPI for business | Failures are costly (inventory, a customer waiting); wants a definitive answer or a human fast | Escalation path, clear reason code, certainty that it will be fixed |

These three personas justify the segment cuts used everywhere downstream: a
first-time user on a low-end phone has a very different cost-to-serve and value profile
from a power user, and the funnel/retention metrics must be able to show that.

## 3. The 7-step journey (payment failure → recovery)

> Designed (v2 brief §4 not available). Steps 1–7 are the funnel the dashboard opens on.

| Step | Event / state | Leaves the funnel when… |
|------|---------------|--------------------------|
| 1. **Intent to pay** | `payment_attempt` starts | — (entry) |
| 2. **Failure / pending** | `payment_attempt.status ∈ {failed, pending}` | payment succeeds (not our population) |
| 3. **Failure screen shown** | failure/pending screen rendered | user retries immediately and succeeds |
| 4. **Help entry** | `help_entry` | user retries, exits the app, or ignores the assistant |
| 5. **Conversation** | one or more `ai_turn` rows | user gives up mid-conversation (abandon) |
| 6. **Outcome** | `outcome ∈ {resolved, escalated, abandoned}` | conversation ends |
| 7. **Recovery / repeat** | `recovered_24h`, `still_resolved_7d`, `repeat_contact_7d` | user pays again, contacts again, or the issue stays unresolved |

## 4. Drop-off hypotheses (where we expect to lose users)

These are the hypotheses the funnel metrics (Phase 3/4) test, one per journey step:

1. **Step 2→3 — failure comprehension.** Users on `TECHNICAL_DECLINE` or
   `BANK_TIMEOUT` drop off more than clear reasons like `INSUFFICIENT_FUNDS`, because
   the message doesn't tell them what to do next.
2. **Step 3→4 — help discoverability.** First-time users on low-end phones have the
   lowest help-entry rate (help is buried or feels risky), even though they need it most.
3. **Step 4→5 — help abandon before first turn.** Latency on low-end devices or a slow
   model kills the conversation before any answer arrives.
4. **Step 5→6 — mid-conversation abandon.** Looping or unclear intents
   (`unclear_repeat`) cause users to give up; these same loops drive disproportionate
   cost (Brief §2.1 "averages hide the story").
5. **Step 6→7 — resolution that doesn't stick.** A user marked "resolved" who contacts
   again within 7 days (`repeat_contact_7d`) means the answer was wrong or incomplete —
   the north-star metric (`still_resolved_7d`) exists to catch exactly this.

Each hypothesis maps to a metric in `03_metric_dictionary.md` and a query in `sql/`
(q01 in particular), so a hiring panel can see a hypothesis → measurement → decision
chain rather than a dashboard that "looks busy".
