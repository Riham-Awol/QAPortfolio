# Automation Examples

> **Real code.** Sections 1–3 are the scripts from my 15 Dec 2026 test cycle ([`qa-runs/2026-12-15`](../../../qa-runs/2026-12-15/)). Section 4 is the TaskFlow test suite. I use Claude as a coding assistant for parts of the automation; I run the tests and review every result.

## 1. Playwright — live UI test with a boundary check (found BUG-02)
From `06-bevsupply-pricing.js`. Tiers on the page: 6+ units $0.50, 48+ units $0.48.
```js
await page.goto(E + '/product/classic-cola-330ml-can', { waitUntil: 'networkidle' });
const qty = page.locator('main input.text-center');
await qty.fill('47'); await qty.press('Tab');
const s47 = (await page.locator('main').innerText()).match(/Subtotal \$([\d.,]+)/)?.[1];
await qty.fill('48'); await qty.press('Tab');
const s48 = (await page.locator('main').innerText()).match(/Subtotal \$([\d.,]+)/)?.[1];
await page.screenshot({ path: 'shots/E-14-bulk-tier-48.png' });
rec('E-14', 'BevSupply', 'Bulk price tier applies at the 48-unit boundary', /* … */
    s47 === '23.50' && s48 === '23.04' ? 'PASS' : 'FAIL');
// actual: 47 → $23.50, 48 → $24.00  → FAIL
```

## 2. Playwright — security checks (session and multi-company isolation)
From `05-taskflow-signout.js` and `03-taskflow-projects.js`.
```js
// T-19: an old session cookie must stop working after sign-out
const old = (await context.cookies()).find(k => k.name === 'tf_session');
await page.getByText('Sign out', { exact: true }).click();
const fresh = await browser.newContext();
await fresh.addCookies([old]);
const p2 = await fresh.newPage();
await p2.goto(ORG + '/dashboard');
expect(p2.url()).toContain('/login');            // PASS: server revoked the session

// T-13: a signed-in user opens another company's workspace
await page.goto(T + '/o/northwind-digital/dashboard');
// PASS: "404 Page not found", no data from that company
```

## 3. Screen-size matrix (6 profiles × 2 apps)
From `07-screen-size-matrix.js`. Phones are emulated in Chromium.
```js
const profiles = {
  'Desktop 1366×768': { viewport: { width: 1366, height: 768 } },
  'Desktop 1920×1080': { viewport: { width: 1920, height: 1080 } },
  'Tablet 768×1024': { viewport: { width: 768, height: 1024 }, isMobile: true, hasTouch: true },
  'Pixel 7 (emulated)': devices['Pixel 7'],
  'iPhone 13 (emulated in Chromium)': devices['iPhone 13'],
  'Small phone 320×640': { viewport: { width: 320, height: 640 }, isMobile: true, hasTouch: true },
};
// per page: sideways overflow, broken images, uncaught JS errors
const r = await page.evaluate(() => ({
  over: document.documentElement.scrollWidth - window.innerWidth,
  broken: [...document.images].filter(i => i.complete && i.naturalWidth === 0).length,
}));
```
Results: [compatibility-matrix.md](compatibility-matrix.md).

## 4. TaskFlow unit and integration tests (Vitest + PostgreSQL, run in CI)
File: `tests/integration/tenancy-permissions.test.js` in [Task-Management-System](https://github.com/Riham-Awol/Task-Management-System).
```js
describe("organization isolation", () => {
  it("cannot load another organization's project even by id", async () => {
    await expect(getAccessibleProject(A.ownerCtx, projB.id)).rejects.toThrow(/not found/i);
    await expect(updateProject(A.ownerCtx, { ...projectInput(), id: projB.id })).rejects.toThrow(/not found/i);
  });

  it("cannot assign work to users of another organization", async () => {
    await expect(createTask(A.ownerCtx, taskInput(projA.id, { assigneeIds: [B.owner.id] })))
      .rejects.toThrow(/not an active member/i);
  });
});
```
**CI status (checked 15 Dec 2026):** 165 tests; latest run 161 passed, 4 failed because of a CI configuration error (BUG-03). Because the test job fails, the browser smoke test and Docker build jobs are skipped. The live UI test T-13 confirms the same isolation rule from the user's side.

## 5. Java + Selenium + Cucumber — in progress
I'm learning this stack on SauceDemo in my `qa-automation-learning` project (Page Object Model, Gherkin feature files, step definitions, hooks, Maven). **No results shown yet:** I'll add the repository link and a fresh report after re-running it.
