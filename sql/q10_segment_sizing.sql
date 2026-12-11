-- Question:   Which merchant segment should lending expand to next?
-- Decision:   The expansion target, by disbursal and cost per approved loan.
-- JD line:    Lending sizing.
-- Technique:  Funnel multiplication by segment.
-- Grain:      One row per merchant segment.

WITH seg AS (
    SELECT merchant_id, segment FROM merchants
),
apps AS (
    SELECT merchant_id, approved, ticket_inr, ai_check_cost_inr
    FROM lending_applications
)
SELECT
    s.segment,
    COUNT(*) AS applications,
    COUNT(*) FILTER (WHERE a.approved) AS approved_loans,
    ROUND(SUM(a.ticket_inr) FILTER (WHERE a.approved) / 10000000.0, 0) AS disbursal_cr,
    ROUND(SUM(a.ai_check_cost_inr) / NULLIF(COUNT(*) FILTER (WHERE a.approved), 0), 0) AS ai_cost_per_loan
FROM seg s
JOIN apps a USING (merchant_id)
GROUP BY s.segment
ORDER BY s.segment;
