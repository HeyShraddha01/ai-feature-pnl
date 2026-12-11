# 01 — Problem, personas and journey

> **Synthetic, illustrative.** Every number here is invented and illustrative; nothing
> describes any real company or system. Source: Brief §1–§3 and §14 (ground rules).
> Personas and journey follow v2 Brief §3–§4.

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

> Follows v2 Brief §4. Steps 1–7 are the funnel the dashboard opens on.

| Step | Event (v2 §5.1) | Funnel metric | Leaves the funnel when… |
|------|-----------------|----------------|--------------------------|
| 1. **Failure / pending** | `payment_failed`, `payment_pending` | failure screens | payment succeeds (not our population) |
| 2. **Help entry** | `help_entry_tapped` | help entry rate | user retries, exits, or ignores the assistant |
| 3. **Conversation started** | `ai_conversation_started` | start rate | user opens help but never sends a turn |
| 4. **Answer shown** | `ai_answer_shown` | answer rate | conversation stalls before an answer |
| 5. **Action taken** | `retry_tapped` / `refund_timeline_viewed` / `escalated_to_agent` | action mix | user takes no action and leaves |
| 6. **Payment succeeds (24 h)** | `payment_success` | 24 h recovery | payment stays failed past 24 h |
| 7. **Still transacting (D7/D30)** | `txn_completed` | retention | user churns after the failure |

## 4. Drop-off hypotheses (where we expect to lose users)

These are the hypotheses the funnel metrics (Phase 3/4) test, one per journey step:

1. **Step 1→2 — help discoverability.** First-time users on low-end phones have the
   lowest help-entry rate (help is buried or feels risky), even though they need it most.
2. **Step 2→3 — help abandon before first turn.** Latency on low-end devices or a slow
   model kills the conversation before any turn is sent.
3. **Step 3→4 — no answer shown.** The assistant answers too slowly or not at all for
   `dispute_money_lost`, so the user never sees an answer.
4. **Step 4→5 — no action.** Looping or unclear intents (`unclear_repeat`) cause users
   to give up instead of retrying or viewing the refund timeline; these same loops drive
   disproportionate cost (Brief §2.1 "averages hide the story").
5. **Step 6→7 — resolution that doesn't stick.** A payment marked recovered but with a
   later repeat contact or churn means the answer was wrong or incomplete — the
   north-star metrics (`still_resolved_7d`, D7/D30 retention) exist to catch exactly
   this.
