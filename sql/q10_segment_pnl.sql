-- Question:   Which user segment has the highest cost per resolved outcome?
-- Decision:   Where to target cost or experience fixes.
-- JD line:    Segmentation; data analysis.
-- Technique:  Multi-way join, aggregation.
-- Grain:      One row per user segment.

WITH cost AS (
    SELECT journey_id, SUM(cost_inr) AS cost_inr
    FROM ai_events GROUP BY journey_id
),
journey_user AS (
    SELECT journey_id, user_id FROM payments
)
SELECT
    u.user_segment,
    COUNT(*) AS conversations,
    COUNT(*) FILTER (WHERE o.still_resolved_7d) AS resolved,
    ROUND(SUM(c.cost_inr) / NULLIF(COUNT(*) FILTER (WHERE o.still_resolved_7d), 0), 2) AS cost_per_resolved_inr
FROM cost c
JOIN outcomes o USING (journey_id)
JOIN journey_user ju USING (journey_id)
JOIN users u USING (user_id)
GROUP BY u.user_segment
ORDER BY u.user_segment;
