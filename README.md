# Wiremit Transfers Service

[![CI](https://github.com/lukeegan54/wiremit-transfer-services/actions/workflows/ci.yml/badge.svg)](https://github.com/lukeegan54/wiremit-transfer-services/actions/workflows/ci.yml)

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

## Task 4: Run it anywhere (where to find everything)

| Brief asks for | File |
| --- | --- |
| A Dockerfile for the API | [`Dockerfile`](Dockerfile) (plus [`.dockerignore`](.dockerignore)) |
| One command that starts the API and database, loading schema and sample data | [`docker-compose.yml`](docker-compose.yml), which mounts `schema.sql` and `seed.sql` into the database's init folder |
| Database settings from environment variables, no real passwords committed | [`.env.example`](.env.example) (placeholders only; `.env` is git-ignored) and [`app/config.py`](app/config.py) |
| A CI workflow that runs the tests on every push | [`.github/workflows/ci.yml`](.github/workflows/ci.yml): a `test` job (pytest against PostgreSQL) and a `docker` job (builds the image, starts the compose stack, calls the API) |
| A short README: start, test, next steps | This file: [Quick start](#quick-start-docker), [Run the tests](#run-the-tests), [What I would do next](#what-i-would-do-next) |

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

## API (Task 3)

| Method and path | Result |
| --- | --- |
| `GET /health` | `200 {"status":"ok"}`, or `503` if the database is unreachable |
| `POST /transfers` | Body `customerId`, `recipientId`, `amount`. `201` with the saved PENDING transfer, or `400` |
| `GET /transfers/{id}` | The transfer, or `404` |
| `PATCH /transfers/{id}/cancel` | `200` with the cancelled transfer; `404` if unknown; `409` if not PENDING |
| `GET /customers/{id}/transfers` | Array, newest first. Optional `?status=PENDING\|PAID\|FAILED\|CANCELLED`. `404` if the customer is unknown |

Example response (`201`). Money is a string so no client loses cents to float rounding:

```json
{"id": 13, "customerId": 1, "recipientId": 1, "amount": "100.00", "fee": "3.00",
 "total": "103.00", "status": "PENDING", "createdAt": "2026-12-10T18:00:00+00:00"}
```

Every error has one shape:

```json
{"error": {"code": "VALIDATION_ERROR",
           "message": "Invalid request: amount must be between 10 and 1000 (USD)",
           "details": [{"field": "amount", "message": "must be between 10 and 1000 (USD)"}]}}
```

## Fee calculation (Task 2)

`app/fees.py` replaces the colleague's function. The original had five problems:

1. `amount * 0.3` charged **30%**, not 3%.
2. `fee == 2` is a comparison, not an assignment, so the **minimum fee was never applied**.
3. `round(fee)` rounded to **whole dollars** instead of cents.
4. Python's `round()` uses banker's rounding (2.5 becomes 2); money needs **round-half-up**.
5. **Binary floats** cannot represent most cents exactly.

The fix uses `Decimal`, `max(rate * amount, 2.00)` and `quantize(0.01, ROUND_HALF_UP)`.
`tests/test_fees.py` covers the five cases from the brief plus rounding boundaries
(for example 83.50 gives 2.51) and invalid input.

## Assumptions

- **Unknown customer or recipient on `POST /transfers` returns `400`**, not 404, because
  the brief lists these under input validation. A recipient that does not exist and one
  that belongs to someone else give the *same* message so ids cannot be probed.
- **Query (b)** counts PENDING and PAID transfers only; FAILED and CANCELLED moved no
  money. "This month" is the current calendar month.
- The fee is rounded half-up to the cent. 3% of an amount with at most 2 decimals has
  at most 4, so this is the only place rounding happens.
- Amounts may have at most 2 decimal places and may be sent as numbers or numeric strings.
- Transfers have no `updated_at`; the brief lists exactly the columns I used.
- `GET /customers/{id}/transfers` returns `404` for an unknown customer rather than an
  empty list, so a typo in the id is not mistaken for "no transfers".

## What I would do next

- **Idempotency keys** on `POST /transfers` so a retried request cannot create a duplicate.
- **Authentication**: today anyone can act for any `customerId`.
- **A payment step** that moves PENDING to PAID or FAILED, and a job that expires stale PENDING transfers (query (a) is the start of that).
- **Pagination** on the list endpoint.
- **Migrations** (for example Alembic) instead of a single `schema.sql`.
- **Structured logging, request ids and metrics.**
- Test the concurrent-cancel race explicitly with threads.
