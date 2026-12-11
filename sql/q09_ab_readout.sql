-- Question:   Which variant wins on outcome without breaching guardrails?
-- Decision:   Whether the treatment ships (primary improves and no guardrail is red).
-- JD line:    A/B testing.
-- Technique:  Joins to experiment assignment, grouped metrics by variant.
-- Grain:      One row per variant.

WITH j2u AS (
    SELECT journey_id, user_id FROM payments
),
assigned AS (
    SELECT o.journey_id, o.recovered_24h, o.still_resolved_7d,
           a.variant
    FROM outcomes o
    JOIN j2u USING (journey_id)
    JOIN experiment_assignments a USING (user_id)
),
cost AS (
    SELECT journey_id, SUM(cost_inr) AS cost_inr FROM ai_events GROUP BY journey_id
)
SELECT
    a.variant,
    COUNT(*) AS conversations,
    ROUND(AVG(a.recovered_24h::INT) * 100, 1) AS recovery_pct,
    ROUND(AVG(a.still_resolved_7d::INT) * 100, 1) AS resolution_pct,
    ROUND(SUM(c.cost_inr) / NULLIF(SUM(a.still_resolved_7d::INT), 0), 2) AS cost_per_resolved
FROM assigned a
LEFT JOIN cost c USING (journey_id)
GROUP BY a.variant
ORDER BY a.variant;
