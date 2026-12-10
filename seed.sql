-- Sample data for local development, demos and the Docker stack. Run AFTER schema.sql.
-- Contains made-up people only; no real customer data.
--
-- IDs come from identity columns, so on a fresh database customers are 1..4,
-- recipients 1..5 and the rows below rely on that order.

INSERT INTO customers (full_name, email, created_at) VALUES
    ('Tendai Moyo',       'tendai.moyo@example.com',       now() - interval '120 days'),
    ('Rutendo Chikwanha', 'rutendo.chikwanha@example.com', now() - interval '90 days'),
    ('Farai Ndlovu',      'farai.ndlovu@example.com',      now() - interval '60 days'),
    -- Never sends a transfer: exercises the "customers with no transfers" query.
    ('Chipo Sibanda',     'chipo.sibanda@example.com',     now() - interval '10 days');

INSERT INTO recipients (customer_id, full_name, bank_name, account_number) VALUES
    (1, 'Grace Moyo',        'CBZ Bank',      '1001234567'),
    (1, 'Blessing Moyo',     'Stanbic Bank',  '2009876543'),
    (2, 'Tapiwa Chikwanha',  'NMB Bank',      '3004455667'),
    (3, 'Nyasha Ndlovu',     'Steward Bank',  '4007788991'),
    (3, 'Memory Dube',       'CBZ Bank',      '1005566778');

-- fee = 3% of amount, minimum 2.00, rounded half-up to cents; total = amount + fee.
-- Rows marked "this month" use GREATEST(...) so they stay inside the current
-- month even if the seed is loaded in the first days of it.
INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    -- Tendai (1): older history, then this month
    (1, 1,  100.00,  3.00,  103.00, 'PAID',      now() - interval '40 days'),
    (1, 1,  250.00,  7.50,  257.50, 'PAID',      now() - interval '33 days'),
    (1, 2,   50.00,  2.00,   52.00, 'PAID',      GREATEST(date_trunc('month', now()), now() - interval '2 days')),
    (1, 1,  400.00, 12.00,  412.00, 'PENDING',   GREATEST(date_trunc('month', now()), now() - interval '3 days')),
    (1, 2,   10.00,  2.00,   12.00, 'CANCELLED', GREATEST(date_trunc('month', now()), now() - interval '1 day')),
    -- Rutendo (2)
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',      GREATEST(date_trunc('month', now()), now() - interval '2 days')),
    (2, 3,   66.67,  2.00,   68.67, 'FAILED',    GREATEST(date_trunc('month', now()), now() - interval '1 day')),
    (2, 3,  120.50,  3.62,  124.12, 'PENDING',   now() - interval '30 minutes'),
    -- Farai (3)
    (3, 4,   75.00,  2.25,   77.25, 'PAID',      GREATEST(date_trunc('month', now()), now() - interval '3 days')),
    (3, 5,  850.00, 25.50,  875.50, 'PENDING',   now() - interval '5 hours'),
    (3, 4,  600.00, 18.00,  618.00, 'PAID',      now() - interval '70 days'),
    (3, 5,   83.50,  2.51,   86.01, 'FAILED',    now() - interval '20 days');
