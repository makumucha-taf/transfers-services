
-- =====================================================
-- WIREMIT TRANSFERS SERVICE
-- DATABASE QUERIES
-- Database: SQLite
-- =====================================================


-- =====================================================
-- QUERY A:
-- List PENDING transfers older than 1 hour.
-- Display customer and recipient names.
-- =====================================================

SELECT
    t.id AS transfer_id,
    c.full_name AS customer_name,
    r.full_name AS recipient_name,
    t.amount_cents / 100.0 AS amount,
    t.fee_cents / 100.0 AS fee,
    t.total_cents / 100.0 AS total,
    t.status,
    t.created_at

FROM transfers t

INNER JOIN customers c
    ON t.customer_id = c.id

INNER JOIN recipients r
    ON t.recipient_id = r.id

WHERE t.status = 'PENDING'

AND datetime(t.created_at) < datetime('now', '-1 hour')

ORDER BY t.created_at ASC;


-- =====================================================
-- QUERY B:
-- Show total amount and total fees per customer
-- for the current month, highest amount first.
-- =====================================================

SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,

    SUM(t.amount_cents) / 100.0 AS total_amount,

    SUM(t.fee_cents) / 100.0 AS total_fees

FROM customers c

INNER JOIN transfers t
    ON c.id = t.customer_id

WHERE t.created_at >= datetime('now', 'start of month')

AND t.created_at < datetime('now', 'start of month', '+1 month')

GROUP BY c.id, c.full_name

ORDER BY SUM(t.amount_cents) DESC;


-- =====================================================
-- QUERY C:
-- List customers who have never sent a transfer.
-- =====================================================

SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    c.email

FROM customers c

LEFT JOIN transfers t
    ON c.id = t.customer_id

WHERE t.id IS NULL;


-- =====================================================
-- END OF DATABASE QUERIES
-- =====================================================