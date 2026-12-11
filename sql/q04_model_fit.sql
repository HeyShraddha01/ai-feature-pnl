-- Question:   How often is a simple status lookup served by the expensive top-tier model?
-- Decision:   Whether tiered routing would cut cost without hurting simple intents.
-- JD line:    Cost efficiency; SQL proficiency.
-- Technique:  Conditional aggregation.
-- Grain:      One row.

SELECT
    COUNT(*) AS status_lookup_turns,
    COUNT(*) FILTER (WHERE model_tier = 'top') AS top_tier_turns,
    ROUND(COUNT(*) FILTER (WHERE model_tier = 'top') * 100.0 / NULLIF(COUNT(*), 0), 1) AS wrong_tier_pct
FROM ai_events
WHERE intent = 'status_lookup';
