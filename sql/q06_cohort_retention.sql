-- Question:   Do help users keep transacting at D7 and D30 versus non-help users?
-- Decision:   Whether a retention lift exists (directional only — self-selection caveat).
-- JD line:    Retention, cohorts.
-- Technique:  CTEs, LEFT JOIN, conditional aggregation.
-- Grain:      One row per group (help vs non-help).

WITH help_users AS (
    SELECT DISTINCT u.user_id
    FROM outcomes o
    JOIN payments p USING (journey_id)
    JOIN users u USING (user_id)
),
failed_users AS (
    SELECT DISTINCT u.user_id
    FROM payments p
    JOIN users u USING (user_id)
    WHERE p.status IN ('failed', 'pending') AND p.ts < DATE '2025-02-01'
),
followup AS (
    SELECT DISTINCT user_id
    FROM payments
    WHERE ts >= DATE '2025-02-01'
)
SELECT
    CASE WHEN h.user_id IS NOT NULL THEN 'help' ELSE 'non_help' END AS grp,
    COUNT(DISTINCT f.user_id) AS cohort_users,
    COUNT(DISTINCT fu.user_id) AS d30_transacting,
    ROUND(COUNT(DISTINCT fu.user_id) * 100.0 / NULLIF(COUNT(DISTINCT f.user_id), 0), 1) AS retention_pct
FROM failed_users f
LEFT JOIN help_users h USING (user_id)
LEFT JOIN followup fu USING (user_id)
GROUP BY 1;
