-- Question:   Which conversations repeat the same intent (loops)?
-- Decision:   Whether loop detection is worth shipping and where it triggers.
-- JD line:    Data analysis; guardrails.
-- Technique:  LAG window function over turns.
-- Grain:      One row (loop summary).

WITH turns AS (
    SELECT journey_id, turn_number, intent,
           LAG(intent) OVER (PARTITION BY journey_id ORDER BY turn_number) AS prev_intent
    FROM ai_events
),
loops AS (
    SELECT journey_id,
           COUNT(*) FILTER (WHERE intent = prev_intent) AS repeated_same_intent
    FROM turns
    GROUP BY journey_id
)
SELECT
    COUNT(*) FILTER (WHERE repeated_same_intent >= 2) AS looping_conversations,
    COUNT(*) AS conversations,
    ROUND(COUNT(*) FILTER (WHERE repeated_same_intent >= 2) * 100.0 / NULLIF(COUNT(*), 0), 1) AS loop_share_pct
FROM loops;
