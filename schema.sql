-- Wiremit transfers service: database schema (PostgreSQL 13+).
-- Loaded once on a fresh database (docker-entrypoint-initdb.d or `psql -f`).
-- Money is always NUMERIC(12,2): exact decimal arithmetic, never floating point.

CREATE TABLE customers (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name   VARCHAR(120) NOT NULL,
    email       VARCHAR(254) NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),

    CONSTRAINT customers_full_name_not_blank CHECK (btrim(full_name) <> ''),
    CONSTRAINT customers_email_format        CHECK (email LIKE '%_@_%')
);

-- One customer, one email (case-insensitive).
CREATE UNIQUE INDEX customers_email_lower_key ON customers (lower(email));

