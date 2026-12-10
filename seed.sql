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

