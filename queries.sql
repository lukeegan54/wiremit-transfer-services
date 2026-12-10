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

