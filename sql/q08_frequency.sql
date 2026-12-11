-- Question:   Does transaction frequency change before vs after a failed payment (help users)?
-- Decision:   Whether helping a user keeps them transacting.
-- JD line:    Frequency.
-- Technique:  CTEs, aggregation.
-- Grain:      One row.

WITH help_users AS (
    SELECT DISTINCT u.user_id
    FROM outcomes o
    JOIN payments p USING (journey_id)
    JOIN users u USING (user_id)
),
before AS (
    SELECT h.user_id, COUNT(*) AS n
    FROM help_users h JOIN payments p USING (user_id)
    WHERE p.ts < DATE '2025-02-01'
    GROUP BY h.user_id
),
after AS (
    SELECT h.user_id, COUNT(*) AS n
    FROM help_users h JOIN payments p USING (user_id)
    WHERE p.ts >= DATE '2025-02-01'
    GROUP BY h.user_id
)
SELECT
    ROUND(AVG(b.n), 2) AS avg_txns_before_failure,
    ROUND(AVG(a.n), 2) AS avg_txns_after_failure
FROM before b JOIN after a USING (user_id);
