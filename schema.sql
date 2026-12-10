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

CREATE TABLE recipients (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id     BIGINT       NOT NULL REFERENCES customers (id) ON DELETE RESTRICT,
    full_name       VARCHAR(120) NOT NULL,
    bank_name       VARCHAR(120) NOT NULL,
    account_number  VARCHAR(34)  NOT NULL,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now(),

    CONSTRAINT recipients_full_name_not_blank CHECK (btrim(full_name) <> ''),
    CONSTRAINT recipients_account_not_blank   CHECK (btrim(account_number) <> ''),
    -- The same customer cannot save the same account twice.
    CONSTRAINT recipients_customer_account_key UNIQUE (customer_id, account_number),
    -- Lets transfers point at (recipient, customer) together; see transfers below.
    CONSTRAINT recipients_id_customer_key UNIQUE (id, customer_id)
);

CREATE INDEX recipients_customer_id_idx ON recipients (customer_id);

CREATE TABLE transfers (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id   BIGINT        NOT NULL REFERENCES customers (id) ON DELETE RESTRICT,
    recipient_id  BIGINT        NOT NULL,
    amount        NUMERIC(12,2) NOT NULL,
    fee           NUMERIC(12,2) NOT NULL,
    total         NUMERIC(12,2) NOT NULL,
    status        VARCHAR(10)   NOT NULL DEFAULT 'PENDING',
    created_at    TIMESTAMPTZ   NOT NULL DEFAULT now(),

    CONSTRAINT transfers_status_valid
        CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED'))
);

ALTER TABLE transfers
    ADD CONSTRAINT transfers_amount_in_range CHECK (amount BETWEEN 10.00 AND 1000.00),
    ADD CONSTRAINT transfers_fee_minimum     CHECK (fee >= 2.00),
    ADD CONSTRAINT transfers_total_is_amount_plus_fee CHECK (total = amount + fee);

-- A transfer's recipient must belong to the transfer's customer. The composite
-- key makes this impossible to violate, not just unlikely.
ALTER TABLE transfers
    ADD CONSTRAINT transfers_recipient_owned_by_customer
    FOREIGN KEY (recipient_id, customer_id)
    REFERENCES recipients (id, customer_id) ON DELETE RESTRICT;

-- Newest-first listing of one customer's transfers (GET /customers/{id}/transfers).
CREATE INDEX transfers_customer_created_idx ON transfers (customer_id, created_at DESC, id DESC);

-- "Stuck pending" report only ever looks at PENDING rows, so index just those.
CREATE INDEX transfers_pending_created_idx ON transfers (created_at) WHERE status = 'PENDING';
