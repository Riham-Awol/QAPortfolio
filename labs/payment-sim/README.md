# PaySim: a fictional payment API for QA practice

A small payment API and merchant console built only for the **Payment Transaction QA** case study in this portfolio.
It is not connected to any real bank, payment switch or card network, and it contains no real or confidential data.
All merchants, payer accounts, API keys and passwords are invented and only work on this local simulator.

| Build | Purpose |
|---|---|
| `SIM_VERSION=1.0` | Contains five **deliberately planted defects** (marked `# PLANTED DEFECT` in `server.py`) so the tests have real behaviour to find |
| `SIM_VERSION=1.1` | The fixed build (default). Used for retesting and in CI |

```bash
python3 server.py                                  # 1.1 on http://127.0.0.1:8790
SIM_VERSION=1.0 PORT=8791 python3 server.py        # the build with planted defects
SIM_TEST_MODE=1 python3 server.py                  # enables POST /__reset for test runs
```
Requirements: Python 3.9+ (standard library only). The database is a fresh SQLite file on every start.

## API (all JSON, header `X-API-Key`)
| Method | Path | Notes |
|---|---|---|
| GET | `/health` | no key needed |
| POST | `/api/payments` | `Idempotency-Key` header required; body `account_id, amount, currency, reference` |
| GET | `/api/payments?reference=` | own transactions only |
| GET | `/api/payments/{id}` | |
| PATCH | `/api/payments/{id}` | only `description` may change |
| DELETE | `/api/payments/{id}` | always 405: use a reversal |
| POST | `/api/payments/{id}/reversal` | APPROVED → REVERSED, payer credited |
| PUT / GET / DELETE | `/api/merchants/me/webhook` | https URLs only |
| GET | `/api/reconciliation?date=YYYY-MM-DD` | totals per merchant and day |

Test triggers: payer `ACC-1002` has 50.00 (insufficient funds), `ACC-1003` is blocked, and a reference starting
with `SLOW-` makes the first processor attempt for an Idempotency-Key time out (504).
