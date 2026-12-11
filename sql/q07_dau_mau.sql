-- Question:   How sticky is the assistant (DAU/MAU)?
-- Decision:   Whether daily engagement supports the cost of the feature.
-- JD line:    DAU/MAU, stickiness.
-- Technique:  Aggregation, CROSS JOIN.
-- Grain:      One row.

WITH help_days AS (
    SELECT user_id, DATE_TRUNC('day', ts) AS d
    FROM app_events
    WHERE event_name = 'help_opened'
),
dau AS (
    SELECT d, COUNT(DISTINCT user_id) AS n FROM help_days GROUP BY d
),
mau AS (
    SELECT COUNT(DISTINCT user_id) AS n FROM help_days
)
SELECT
    ROUND(AVG(dau.n), 0) AS avg_dau,
    MAX(mau.n) AS mau,
    ROUND(AVG(dau.n) / NULLIF(MAX(mau.n), 0), 3) AS dau_mau_ratio
FROM dau CROSS JOIN mau;
