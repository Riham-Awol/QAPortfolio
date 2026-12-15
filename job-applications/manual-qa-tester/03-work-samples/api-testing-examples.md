# API testing examples (15 Dec 2026)

Real requests against the two live back ends. Script: [`qa-runs/2026-12-15/scripts/08-api-checks.py`](../../../qa-runs/2026-12-15/scripts/08-api-checks.py).

- BevSupply API: `https://bevsupply-api.onrender.com`
- TaskFlow API: `https://shi-task-management-system.vercel.app/api`

| ID | App | Request | What it checks | Expected | Actual | Result |
|---|---|---|---|---|---|---|
| API-01 | BevSupply | `GET /api/health` | Service is up | 200 | 200 | **Pass** |
| API-02 | BevSupply | `GET /api/products?limit=5` | Product list returned | 200 | 500 | **Fail** |
| API-03 | BevSupply | `GET /api/categories` | Category list returned | 200 | 500 | **Fail** |
| API-04 | BevSupply | `POST /api/auth/login` | Wrong credentials rejected with 401 and a clear message | 401 | 500 | **Fail** |
| API-05 | BevSupply | `POST /api/auth/login` | Invalid body rejected with 400 validation error | 400 | 400 | **Pass** |
| API-06 | BevSupply | `GET /api/auth/me` | No token → 401 | 401 | 401 | **Pass** |
| API-07 | BevSupply | `POST /api/payments/checkout-session` | Payment session without login → 401 | 401 | 401 | **Pass** |
| API-08 | BevSupply | `POST /api/coupons/validate` | Unknown coupon rejected | 4xx | 500 | **Fail** |
| API-09 | TaskFlow | `GET /api/health` | Service and database are up | 200 | 200 | **Pass** |
| API-10 | TaskFlow | `GET /api/search?q=test` | Search without a session → 401 | 401 | 401 | **Pass** |
| API-11 | TaskFlow | `GET /api/notifications` | Notifications without a session → 401 | 401 | 401 | **Pass** |

## What the results show

BevSupply: the 4 failures share one pattern. Every request that reaches the database returns `500 Internal server error`. Requests that are rejected *before* the database answer correctly: a validation error gives 400, a missing token gives 401. `/api/health` still says the service is up, because it does not check the database. This narrowed BUG-01 down to the API server's database connection.

TaskFlow: health is OK, and protected endpoints refuse requests without a session (401).

## Example responses

```http
POST /api/auth/login        {"email":"not-an-email"}
→ 400 {"success":false,"message":"Validation failed","details":{"email":["Invalid email"], ...}}

POST /api/auth/login        {"email":"qa.nobody@example.com","password":"WrongPass123!"}
→ 500 {"success":false,"message":"Internal server error"}      (expected 401)

GET  /api/auth/me           (no token)
→ 401 {"success":false,"message":"Missing access token"}
```

## The same checks as Postman tests

```javascript
// Login – wrong password
pm.test('Status is 401', () => pm.response.to.have.status(401));
pm.test('Clear error message', () => pm.expect(pm.response.json().message).to.match(/invalid|incorrect/i));

// Me – no token
pm.test('Status is 401', () => pm.response.to.have.status(401));
```
_This Postman snippet shows how I would write the same checks in a collection. It has not been run as a collection._
