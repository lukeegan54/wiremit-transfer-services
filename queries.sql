-- Reporting queries for the transfers service (PostgreSQL).
-- Run with:  psql -d transfers -f queries.sql

-- (a) PENDING transfers older than 1 hour, with customer and recipient names.
--     Oldest first, so the transfers stuck the longest are at the top.
SELECT t.id,
       c.full_name AS customer_name,
       r.full_name AS recipient_name,
       t.amount,
       t.fee,
       t.total,
       t.created_at,
       now() - t.created_at AS age
FROM transfers t
JOIN customers  c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < now() - interval '1 hour'
ORDER BY t.created_at ASC;

-- (b) Total amount and total fees per customer for the current calendar month,
--     highest total amount first.
--     Assumption: FAILED and CANCELLED transfers are excluded because no money
--     moved; PENDING and PAID count. Customers with no qualifying transfers
--     this month do not appear.
SELECT c.id AS customer_id,
       c.full_name AS customer_name,
       COUNT(*)    AS transfer_count,
       SUM(t.amount) AS total_amount,
       SUM(t.fee)    AS total_fees
FROM customers c
JOIN transfers t ON t.customer_id = c.id
WHERE t.status IN ('PENDING', 'PAID')
  AND t.created_at >= date_trunc('month', now())
  AND t.created_at <  date_trunc('month', now()) + interval '1 month'
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC, c.full_name ASC;

-- (c) Customers who have never sent a transfer (any status).
SELECT c.id, c.full_name, c.email, c.created_at
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM transfers t WHERE t.customer_id = c.id
)
ORDER BY c.created_at;
