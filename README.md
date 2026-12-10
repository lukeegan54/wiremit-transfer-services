# Wiremit Transfers Service

Wiremit Graduate Trainee (Engineering) take-home practical: the first version of a
transfers service. Customers send USD to saved recipients; Wiremit charges **3% of the
amount, minimum USD 2.00**, and the customer pays amount + fee. Amounts must be
between USD 10 and USD 1,000.

Built with **Python 3.12, FastAPI and PostgreSQL** (psycopg 3, plain SQL).

## Where I focused, and why

**Backend.** I spent most of my time on correctness and validation rather than extra
features:

- Money is `Decimal` in Python and `NUMERIC(12,2)` in PostgreSQL, never floats.
- The database enforces the rules too (status values, amount range, minimum fee,
  `total = amount + fee`, and "a recipient must belong to the transfer's customer" via
  a composite foreign key), so a bug in the API cannot store bad data.
- Every invalid request gets a `400` with a readable message, and all problems are
  reported in one response.
- Cancelling is one atomic `UPDATE ... WHERE status = 'PENDING'`, so there is no
  read-then-write race.
- Tests run against a real PostgreSQL, not mocks.

## Quick start (Docker)

```bash
cp .env.example .env          # placeholder values; edit if you like
docker compose up --build
```

This starts PostgreSQL (loading `schema.sql` and `seed.sql` on first run) and the API
on <http://localhost:8000>. Interactive docs: <http://localhost:8000/docs>.

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/transfers -H 'content-type: application/json' \
     -d '{"customerId":1,"recipientId":1,"amount":100}'
```

Reset the database to the sample data with `docker compose down --volumes`, then `up` again.

## Run without Docker

You need Python 3.12+ and a PostgreSQL server.

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

createdb transfers
psql -d transfers -f schema.sql -f seed.sql
export POSTGRES_USER=... POSTGRES_PASSWORD=... POSTGRES_DB=transfers   # see .env.example
uvicorn app.main:create_app --factory --reload
```

## Run the tests

The API tests need a PostgreSQL database whose name ends in `_test`. **Each test drops
and rebuilds the `public` schema**, so the suite refuses to run against any other name.

```bash
createdb transfers_test
export POSTGRES_DB=transfers_test POSTGRES_USER=... POSTGRES_PASSWORD=... POSTGRES_HOST=localhost
pytest
```

The fee and validation unit tests need no database. CI (`.github/workflows/ci.yml`)
runs the full suite on every push against a PostgreSQL service container, then builds the
image and smoke-tests the compose stack.

## Database (Task 1)

| File | Purpose |
| --- | --- |
| `schema.sql` | `customers`, `recipients`, `transfers`, constraints and indexes |
| `seed.sql` | 4 customers, 5 recipients, 12 transfers across all four statuses |
| `queries.sql` | (a) PENDING older than 1 hour, (b) monthly totals per customer, (c) customers with no transfers |

Run the queries with `psql -d transfers -f queries.sql`.
