-- Question:   What does one resolved outcome cost in AI spend?
-- Decision:   Whether the AI feature earns its cost at the current resolution rate.
-- JD line:    Unit economics; SQL proficiency.
-- Technique:  Aggregation over a join.
-- Grain:      One row (monthly).

WITH cost AS (
    SELECT journey_id, SUM(cost_inr) AS cost_inr
    FROM ai_events
    GROUP BY journey_id
),
joined AS (
    SELECT c.cost_inr, o.still_resolved_7d
    FROM cost c
    JOIN outcomes o USING (journey_id)
)
SELECT
    ROUND(SUM(cost_inr), 0) AS total_ai_cost_inr,
    COUNT(*) FILTER (WHERE still_resolved_7d) AS resolved_outcomes,
    ROUND(SUM(cost_inr) / NULLIF(COUNT(*) FILTER (WHERE still_resolved_7d), 0), 2) AS cost_per_resolved_inr
FROM joined;
