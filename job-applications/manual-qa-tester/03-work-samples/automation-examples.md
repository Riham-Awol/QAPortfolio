# Automation Examples

> **Real code** from my 5C Mentorship repository (`Riham-Awol/mentee-mentor`, private). I use Claude as a coding assistant for parts of the automation; I run the suites and review the results.

## 1. Playwright (TypeScript) — login tests
File: `tests/login.spec.ts` · ran in Chromium, Firefox and WebKit on the nightly run of 14 Dec 2026 (all passed).

```ts
test.describe('Authentication: Login Flow', () => {
  test.beforeEach(async ({ page }) => { await openLoginPage(page); });

  test('TC-05: Successful Mentee Login', async ({ page }) => {
    await loginAsUser(page, 'alice.mentee@example.com', 'Password@123');
  });

  test('TC-06: Login failure with incorrect password', async ({ page }) => {
    await page.locator('input[name="email"]').fill('alice.mentee@example.com');
    await page.locator('input[name="password"]').fill('WrongPassword!99');
    await page.getByRole('button', { name: 'Enter Dashboard' }).click();
    await expect(page.locator('.bg-rose-50')).toBeVisible({ timeout: 15000 });
  });

  test('TC-08: Login fails with invalid email format', async ({ page }) => {
    const emailInput = page.locator('input[name="email"]');
    await emailInput.fill('not-an-email');
    await emailInput.blur();
    const isInvalid = await emailInput.evaluate((el: HTMLInputElement) => !el.validity.valid);
    expect(isInvalid).toBeTruthy();
  });
});
```
Structure: page objects in `tests/pages/` (`billing.page.ts`, `program.page.ts`), login helpers in `tests/helpers/`, seeded data in `tests/test-data/`, separate configs for cross-browser (`playwright.crossbrowser.config.ts`) and the 5C golden path.

## 2. Cross-browser config (Chromium, WebKit, Firefox, Edge) — simplified from `playwright.crossbrowser.config.ts`
```ts
projects: [
  { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  { name: 'webkit',   use: { ...devices['Desktop Safari'] } },
  { name: 'firefox',  use: { ...devices['Desktop Firefox'] } },
  { name: 'edge',     use: { ...devices['Desktop Edge'], channel: 'msedge' } },
],
use: { screenshot: 'on', trace: 'retain-on-failure' },
```

## 3. Selenium WebDriver (Python) — independent cross-check
File: `tests/workbook/selenium/e2e_001_registration.py`. After the Playwright steps, a fresh browser checks what the user sees; then the database is queried to confirm exactly one verified account exists.
```python
d.get(f"{BASE}/login")
w.until(EC.presence_of_element_located((By.NAME, "email"))).send_keys("NIA.SIGNUP@example.com")
d.find_element(By.NAME, "password").send_keys("Password@123")
d.find_element(By.XPATH, "//button[normalize-space()='Enter Dashboard']").click()
w.until(lambda x: "/home" in x.current_url)
```

## 4. CI — nightly regression (GitHub Actions)
Steps of `.github/workflows/nightly-regression.yml` and their results on 14 Dec 2026 (run 49339890062):

| Step | Result |
|---|---|
| 1. Unit — earnings and compensation model | 168 passed |
| 2. 5C API — authorization, payments, refunds, reconciliation | 164 passed, 1 skipped |
| 3. 5C E2E — golden path, recovery, time zones | 13 passed |
| 4. Browser regression (Chromium) | 74 passed |
| 5. Postman collection (Newman) | 20 requests, 29 assertions, 0 failed |
| 6. Browser regression (WebKit) | 53 passed |
| 7. Browser regression (Firefox) | 53 passed |

## 5. Java + Selenium + Cucumber — in progress
I'm learning this stack on SauceDemo in my `qa-automation-learning` project (Page Object Model, Gherkin feature files, step definitions, hooks, Maven). **Not shown with results yet:** I'll add the repository link and a fresh report after re-running it. Earlier runs I noted were 3/3 API scenarios and 5/6 UI scenarios; I won't present those as current until I re-run them.
