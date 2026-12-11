-- Question:   Where do users drop off between failure and recovery?
-- Decision:   Which funnel step to fix first.
-- JD line:    Conversion rates, drop-offs; SQL proficiency.
-- Technique:  CTEs, conditional counts by step.
-- Grain:      One row per funnel step per platform.

WITH jp AS (
    SELECT p.journey_id, p.status, u.platform, u.user_id
    FROM payments p
    JOIN users u USING (user_id)
    WHERE p.ts >= DATE '2025-01-01' AND p.ts < DATE '2025-02-01'
),
funnel AS (
    SELECT
        platform,
        COUNT(DISTINCT journey_id) FILTER (WHERE status IN ('failed', 'pending')) AS failed_pending,
        COUNT(DISTINCT o.journey_id) AS help_entries,
        COUNT(DISTINCT o.journey_id) FILTER (WHERE o.still_resolved_7d) AS resolved_7d,
        COUNT(DISTINCT o.journey_id) FILTER (WHERE o.recovered_24h) AS recovered_24h
    FROM jp
    LEFT JOIN outcomes o USING (journey_id)
    GROUP BY platform
)
SELECT
    platform,
    failed_pending,
    help_entries,
    resolved_7d,
    recovered_24h,
    ROUND(help_entries * 100.0 / NULLIF(failed_pending, 0), 1) AS help_entry_pct,
    ROUND(resolved_7d * 100.0 / NULLIF(help_entries, 0), 1)  AS resolution_pct
FROM funnel
ORDER BY platform;
