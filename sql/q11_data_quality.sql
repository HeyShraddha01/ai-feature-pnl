-- Question:   Is journey_id present on AI events and does every journey have an outcome?
-- Decision:   Whether the per-journey P&L (ADR 0010) can be trusted.
-- JD line:    Data quality; SQL proficiency.
-- Technique:  Aggregation, LEFT JOIN.
-- Grain:      One row.

WITH ai_journeys AS (
    SELECT DISTINCT journey_id FROM ai_events
)
SELECT
    (SELECT COUNT(*) FROM ai_events) AS ai_turns,
    (SELECT COUNT(journey_id) FROM ai_events) AS turns_with_journey_id,
    (SELECT ROUND(COUNT(journey_id) * 100.0 / NULLIF(COUNT(*), 0), 2) FROM ai_events) AS journey_id_coverage_pct,
    COUNT(*) AS ai_journeys,
    COUNT(o.journey_id) AS journeys_with_outcome,
    ROUND(COUNT(o.journey_id) * 100.0 / NULLIF(COUNT(*), 0), 2) AS outcome_match_pct
FROM ai_journeys a
LEFT JOIN outcomes o USING (journey_id);
