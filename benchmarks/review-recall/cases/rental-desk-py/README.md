# Rental desk

Counter software for a small equipment rental shop (bikes, kayaks, skis, tools): the
catalogue, customers, reservations, check-out, returns, deposits, late fees, service
of the equipment and the messages sent to customers.

It is made of four programs that share one SQLite database:

| Program | What it does |
| --- | --- |
| `rentdesk-server` | The HTTP API (FastAPI). Everything goes through it at the counter. |
| `rentdesk` | The counter's command line (Typer). Talks to the server over HTTP. |
| `rentdesk-jobs` | Reminders, expiry of unpaid holds, the outbox, daily totals, service flags. |
| `rentdesk-transfer` | Spreadsheet imports and exports, backups. Runs next to the database. |

## Layout

```
src/
  shop_config/    settings read from the environment and .env
  shop_store/     SQLite tables, one module per table family
  shop_domain/    prices, availability, bookings, rentals, returns, deposits
  shop_api/       FastAPI application and its routes
  shop_jobs/      background jobs and the outbox mailer
  shop_transfer/  CSV imports/exports and backups
  shop_cli/       the counter command line and its HTTP client
tests/            pytest suite
scripts/          demo data
config/           example configuration
```

## Running it

Python 3.12 is required.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e . --no-deps

cp config/rentdesk.env.example .env
python scripts/demo_data.py          # a manager "admin" / "admin-pass", a clerk and some stock
rentdesk-server                      # http://127.0.0.1:8040, docs at /docs
```

In another terminal:

```bash
rentdesk login --user admin          # the token is kept in ~/.config/rentdesk/profile.json
rentdesk items list
rentdesk customers find rossi
rentdesk rentals out 1 BK-001 --due "tomorrow 18:00"
rentdesk rentals back 1 --condition good
```

The jobs are meant to run every few minutes from the system scheduler:

```bash
rentdesk-jobs all             # once
rentdesk-jobs all --every 10  # keep running
```

Messages are written as `.eml` files into `RENTDESK_MAIL_DIR`, where the shop's mail
client picks them up.

## Tests and checks

```bash
pytest
ruff check src tests
ruff format --check src tests
mypy
```

The suite runs offline on temporary databases.

## Configuration

Every key is optional; see `config/rentdesk.env.example` for the full list. The ones
the desk asks about most:

| Key | Default | Meaning |
| --- | --- | --- |
| `RENTDESK_DB_PATH` | `var/rentdesk.sqlite3` | The database file. |
| `RENTDESK_TIMEZONE` | `Europe/Rome` | The shop's time zone: business days, receipts, typed times. |
| `RENTDESK_LATE_GRACE_MINUTES` | `60` | How late a return can be before it costs anything. |
| `RENTDESK_RESERVATION_HOLD_HOURS` | `24` | How long an unconfirmed reservation is kept after it starts. |
| `RENTDESK_MAX_RENTAL_DAYS` | `14` | Longest rental or reservation. |
| `RENTDESK_MAX_OPEN_RENTALS` | `3` | Items one customer may have out at once. |
| `RENTDESK_PAGE_DEFAULT` / `RENTDESK_PAGE_MAX` | `50` / `100` | Page sizes of the API lists. |

## Shop rules in the code

- Prices are per started day. A Saturday pickup returned by Monday at the opening
  hour (`RENTDESK_WEEKEND_RETURN_HOUR`, 10:00) counts as one day.
- Silver and gold customers get 5% and 10% off; rentals of a week or more get another 10%.
- Late fees are per started hour after the due time, once the grace period has passed,
  capped per day by the item's category.
- The deposit is the item's own, or its category's when the item has none. At return
  it covers late fees and damage first; the rest is handed back.
- Customers need a checked identity document and must be at least 18.
- Erasing a customer clears their personal data but keeps their rentals and payments
  for the accounts.

## Spreadsheets

`rentdesk-transfer import-catalog`, `import-customers` and `import-bookings` read CSV
files saved with commas or semicolons; the first line holds the column names. The
module docstrings in `src/shop_transfer/` list the columns of each file. The catalogue
can also be uploaded from the counter with `rentdesk items import`.
