// What Chrome DevTools would show, captured with Playwright so it can be saved as evidence:
// console errors, failed network requests with status codes, request/response of a failing API call,
// cookie flags, web storage keys, and load timing. Read-only: signs in only with a wrong password on BevSupply.
const { chromium } = require('playwright');
const fs = require('fs');
const out = [];
const TARGETS = [
  ['BevSupply', 'Home', 'https://e-commerce-frontend-eta-lac.vercel.app/'],
  ['CineVault', 'Home', 'https://cinevault-sigma-gold.vercel.app/'],
  ['TaskFlow', 'Login', 'https://shi-task-management-system.vercel.app/login'],
];
(async () => {
  const b = await chromium.launch();
  for (const [app, page, url] of TARGETS) {
    const c = await b.newContext({ viewport: { width: 1366, height: 900 } }); const p = await c.newPage();
    const consoleErrors = [], failed = [], blocked = [];
    p.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 180)); });
    p.on('response', r => { if (r.status() >= 400) failed.push({ status: r.status(), type: r.request().resourceType(), url: r.url().slice(0, 140) }); });
    p.on('requestfailed', r => blocked.push({ url: r.url().slice(0, 120), error: (r.failure() || {}).errorText }));
    const t0 = Date.now(); await p.goto(url, { waitUntil: 'load', timeout: 60000 }); const loadMs = Date.now() - t0;
    await p.waitForTimeout(3000);
    const nav = await p.evaluate(() => { const n = performance.getEntriesByType('navigation')[0]; return n ? { ttfbMs: Math.round(n.responseStart), domContentLoadedMs: Math.round(n.domContentLoadedEventEnd), loadMs: Math.round(n.loadEventEnd), transferKB: Math.round(n.transferSize / 1024) } : null; });
    const storage = await p.evaluate(() => ({ localStorage: Object.keys(localStorage), sessionStorage: Object.keys(sessionStorage) }));
    out.push({ app, page, url, date: '2026-12-15', browser: 'Chromium 158 (Playwright), desktop 1366×900', timing: nav, wallClockLoadMs: loadMs, consoleErrors, failedResponses: failed, failedRequests: blocked, storage });
    console.log(app, 'console', consoleErrors.length, 'HTTP>=400', failed.length, 'request failures', blocked.length, nav);
    await c.close();
  }
  // BevSupply sign-in: the request and response behind BUG-01, as seen in the Network panel
  { const c = await b.newContext(); const p = await c.newPage(); let rec = null;
    p.on('response', async r => { if (r.request().method() === 'POST' && /bevsupply-api|\/api\//.test(r.url())) { let body = ''; try { body = (await r.text()).slice(0, 200); } catch (e) {} rec = { method: 'POST', url: r.url(), status: r.status(), requestBody: (r.request().postData() || '').replace(/"password":"[^"]*"/, '"password":"(hidden)"'), responseBody: body }; } });
    await p.goto('https://e-commerce-frontend-eta-lac.vercel.app/login', { waitUntil: 'networkidle' });
    await p.fill('main input[type=email]', 'qa.nobody@example.com'); await p.fill('main input[type=password]', 'WrongPass123!');
    await p.click('main button:has-text("Sign in")'); await p.waitForTimeout(6000);
    out.push({ app: 'BevSupply', page: 'Sign-in request (Network panel)', request: rec }); console.log('sign-in', rec && rec.status, rec && rec.responseBody); await c.close(); }
  // TaskFlow session cookie flags (Application panel), using the signed-in QA owner session
  if (fs.existsSync('owner-state.json')) {
    const c = await b.newContext({ storageState: 'owner-state.json' }); const p = await c.newPage();
    await p.goto('https://shi-task-management-system.vercel.app/o/qa-test-workspace/dashboard'); await p.waitForTimeout(2500);
    const cookies = (await c.cookies()).map(k => ({ name: k.name, httpOnly: k.httpOnly, secure: k.secure, sameSite: k.sameSite, session: k.expires === -1 }));
    out.push({ app: 'TaskFlow', page: 'Cookies (Application panel)', cookies }); console.log('cookies', JSON.stringify(cookies)); await c.close();
  }
  fs.writeFileSync('results/devtools.json', JSON.stringify(out, null, 1));
  await b.close();
})();
