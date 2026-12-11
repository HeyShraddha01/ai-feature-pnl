-- Question:   How long do conversations run, and where does the cost tail live?
-- Decision:   Whether loop detection would cut the cost tail.
-- JD line:    Data analysis; cost concentration.
-- Technique:  CASE bucketing, aggregation.
-- Grain:      One row per turn-count bucket.

WITH turns AS (
    SELECT journey_id, intent, COUNT(*) AS n_turns, SUM(cost_inr) AS cost_inr
    FROM ai_events
    GROUP BY journey_id, intent
)
SELECT
    CASE
        WHEN n_turns = 1 THEN '1'
        WHEN n_turns <= 3 THEN '2-3'
        WHEN n_turns <= 6 THEN '4-6'
        WHEN n_turns <= 10 THEN '7-10'
        ELSE '11+'
    END AS turn_bucket,
    COUNT(*) AS conversations,
    ROUND(SUM(cost_inr), 0) AS cost_inr,
    ROUND(AVG(cost_inr), 2) AS avg_cost_per_conversation
FROM turns
GROUP BY 1
ORDER BY MIN(n_turns);
