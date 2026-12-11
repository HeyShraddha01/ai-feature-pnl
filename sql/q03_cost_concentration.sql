-- Question:   What share of AI cost comes from the top 10% of conversations?
-- Decision:   Whether a long tail of conversations drives the cost (and a policy is needed).
-- JD line:    Data analysis; concentration.
-- Technique:  Window function (NTILE).
-- Grain:      One row (decile summary).

WITH cost AS (
    SELECT journey_id, SUM(cost_inr) AS cost_inr
    FROM ai_events
    GROUP BY journey_id
),
deciles AS (
    SELECT cost_inr, NTILE(10) OVER (ORDER BY cost_inr DESC) AS decile
    FROM cost
)
SELECT
    ROUND(SUM(cost_inr) FILTER (WHERE decile = 1), 0) AS top_decile_cost_inr,
    ROUND(SUM(cost_inr), 0) AS total_cost_inr,
    ROUND(SUM(cost_inr) FILTER (WHERE decile = 1) * 100.0 / SUM(cost_inr), 1) AS top10_share_pct
FROM deciles;
