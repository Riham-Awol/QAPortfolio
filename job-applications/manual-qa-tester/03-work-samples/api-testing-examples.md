# API Testing Examples (Postman / Newman)

> **Real work** — `tests/postman/saas-api-collection.json` in the 5C repository. Runs in the nightly pipeline: **20 requests, 29 assertions, 0 failures** on 14 Dec 2026.

## Collection structure
| Folder | Requests |
|---|---|
| Auth | Login – Mentee · Login – Mentor · **Login – Invalid Credentials** · Refresh Token · Auth Status · Logout |
| Profile | Get Profile · Update Profile · **Get Profile – Unauthenticated** |
| Programs | List Programs · Mentor – My Programs · Create Program · Delete Program |
| Billing | Get Billing – Mentee · Get Subscriptions – Mentee |
| Role permissions | **Mentee cannot create program** · **Mentee cannot access admin billing** · Notifications – Authenticated |

## Assertions (copied from the collection)
**Positive — login returns a token, saved for later requests**
```js
pm.test('Status 201', () => pm.response.to.have.status(201));
pm.test('Has access_token', () => {
  const body = pm.response.json();
  pm.expect(body).to.have.property('access_token');
  pm.environment.set('access_token', body.access_token);
  pm.environment.set('refresh_token', body.refresh_token);
});
pm.test('Has user data', () => {
  const user = pm.response.json().user || pm.response.json();
  pm.expect(user).to.have.any.keys('_id', 'email', 'name');
});
```
**Negative — wrong credentials**
```js
pm.test('Status 400', () => pm.response.to.have.status(400));
pm.test('Has error', () => pm.expect(pm.response.json()).to.have.property('error'));
```
**Authentication — no token**
```js
pm.test('Status 401', () => pm.response.to.have.status(401));
```
**Authorization — wrong role**
```js
pm.test('Status 403', () => pm.response.to.have.status(403));
```

## How it runs
```bash
npx newman run tests/postman/saas-api-collection.json -e tests/postman/staging-environment.json
```

## Workbook API checks
Each workbook case also has its own collection (e.g. `E2E-033.postman_collection.json`: 80 assertions — 31 failed on the build as received, 80/80 after fixes). That before/after result is how I prove a fix at API level.
