// Investigation of an error seen in 10-taskflow-rbac.js: Developer opening Finance → /finance/expenses → "Unexpected error".
// Repeats the request, isolates the URL, compares roles, and records what DevTools would show
// (document status, failed requests, console errors). Uses the per-role sessions saved by script 10.
const { chromium } = require('playwright');
const fs = require('fs');
const T = 'https://shi-task-management-system.vercel.app', O = `${T}/o/qa-test-workspace`;
const log = [];
(async () => {
  const b = await chromium.launch();
  for (const [k, state] of [['dev', 'states/dev.json'], ['owner', 'owner-state.json'], ['pm', 'states/pm.json'], ['viewer', 'states/viewer.json']]) {
    const c = await b.newContext({ storageState: state, viewport: { width: 1366, height: 900 } }); const p = await c.newPage();
    const consoleErr = [], failed = [], docs = [];
    p.on('console', m => { if (m.type() === 'error') consoleErr.push(m.text().slice(0, 200)); });
    p.on('response', r => { const t = r.request().resourceType(); if (t === 'document') docs.push(`${r.status()} ${r.url().replace(T, '')}`); else if (r.status() >= 400) failed.push(`${r.status()} ${t} ${r.url().replace(T, '')}`); });
    for (const [name, url] of [['Finance', '/finance'], ['Expenses (direct URL)', '/finance/expenses']]) {
      const attempts = [];
      for (let i = 1; i <= 3; i++) {
        consoleErr.length = 0; failed.length = 0; docs.length = 0;
        await p.goto(O + url, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(3000);
        const text = await p.locator('body').innerText();
        const outcome = /Something went sideways|Unexpected error/i.test(text) ? `Error page (reference ${(text.match(/Reference\s+(\d+)/) || [])[1] || '?'})`
          : /You don.t have access/i.test(text) ? 'Access denied message' : 'Page rendered';
        attempts.push({ attempt: i, final: p.url().replace(T, ''), outcome, documents: [...docs], failedRequests: [...failed], consoleErrors: [...consoleErr] });
        if (i === 1) await p.screenshot({ path: `shots/INV-${k}-${url.replace(/\W+/g, '-').replace(/^-/, '')}.png` });
      }
      log.push({ role: k, check: name, attempts });
      console.log(k, name, attempts.map(a => a.outcome).join(' | '));
    }
    await c.close();
  }
  fs.writeFileSync('results/expenses-investigation.json', JSON.stringify(log, null, 1));
  await b.close();
})();
