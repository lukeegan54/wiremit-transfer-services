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

