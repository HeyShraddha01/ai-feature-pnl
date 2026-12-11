-- Question:   What value is created, and what do escalated cases cost?
-- Decision:   Whether the AI feature is net-positive before counting fixed costs.
-- JD line:    Finance collaboration; value measurement.
-- Technique:  Conditional aggregation, CROSS JOIN.
-- Grain:      One row.

SELECT
    COUNT(*) FILTER (WHERE o.still_resolved_7d) AS resolved_outcomes,
    COUNT(*) FILTER (WHERE o.outcome = 'escalated') AS escalated_cases,
    ROUND(COUNT(*) FILTER (WHERE o.still_resolved_7d) * MAX(sc.human_cost_per_contact), 0) AS value_created_inr,
    ROUND(COUNT(*) FILTER (WHERE o.outcome = 'escalated') * MAX(sc.escalated_case_cost), 0) AS escalated_cost_inr
FROM outcomes o
CROSS JOIN support_costs sc;
