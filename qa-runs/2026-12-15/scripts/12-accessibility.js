// Basic accessibility checks on the live apps, with WCAG 2.2 AA as the reference.
// Automated part: axe-core (rules tagged wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa).
// Scripted manual-style part: keyboard Tab order and visible focus, heading outline, form error identification,
// and modal keyboard behaviour. Automated checks find only part of the issues; this is NOT a WCAG audit or conformance claim.
// Needs: npm i axe-core playwright; owner-state.json for the TaskFlow modal check (optional).
const { chromium } = require('playwright');
const fs = require('fs');
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const TARGETS = [
  ['TaskFlow', 'Login', 'https://shi-task-management-system.vercel.app/login'],
  ['BevSupply', 'Home', 'https://e-commerce-frontend-eta-lac.vercel.app/'],
  ['BrandAI', 'Home', 'https://brandai-app.vercel.app/'],
  ['CineVault', 'Home', 'https://cinevault-sigma-gold.vercel.app/'],
  ['Her Solution', 'Home', 'https://hersolution.vercel.app/'],
  ['Yora Beauty', 'Home', 'https://beautylux.onrender.com/'],
];
const out = [];
fs.mkdirSync('results', { recursive: true }); fs.mkdirSync('shots', { recursive: true });

async function keyboard(p, n = 20) {
  await p.evaluate(() => { document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); });
  const stops = [];
  for (let i = 0; i < n; i++) {
    await p.keyboard.press('Tab'); await p.waitForTimeout(120);
    stops.push(await p.evaluate(() => {
      const e = document.activeElement; if (!e || e === document.body) return null;
      const s = getComputedStyle(e);
      const ring = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || (s.boxShadow && s.boxShadow !== 'none');
      const name = (e.getAttribute('aria-label') || e.innerText || e.value || e.getAttribute('placeholder') || e.getAttribute('title') || '').trim().slice(0, 40);
      return { tag: e.tagName.toLowerCase(), name, visibleFocus: !!ring, focusVisible: e.matches(':focus-visible') };
    }));
  }
  return stops.filter(Boolean);
}

(async () => {
  const b = await chromium.launch();
  for (const [app, page, url] of TARGETS) {
    // bypassCSP: Yora Beauty's Content-Security-Policy blocks the injected axe script (a test-tool limitation,
    // not an app defect). Bypassing it affects only this test browser.
    const c = await b.newContext({ viewport: { width: 1366, height: 900 }, bypassCSP: true }); const p = await c.newPage();
    const rec = { app, page, url, date: '2026-12-15', browser: 'Chromium 158 (Playwright), desktop 1366×900', note: 'CSP bypassed in the test browser so axe-core could be injected' };
    try {
      await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 }); await p.waitForTimeout(1500);
      await p.addScriptTag({ content: AXE });
      const axe = await p.evaluate(async () => {
        const r = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations', 'incomplete'] });
        return { violations: r.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length, wcag: v.tags.filter(t => /^wcag\d/.test(t)), sample: v.nodes[0] && v.nodes[0].target.join(' ') })),
                 needsReview: r.incomplete.map(v => ({ id: v.id, nodes: v.nodes.length })) };
      });
      rec.axe = axe;
      rec.headings = await p.evaluate(() => [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(h => ({ level: +h.tagName[1], text: h.innerText.trim().slice(0, 50) })));
      const lv = rec.headings.map(h => h.level);
      rec.headingCheck = { h1Count: lv.filter(l => l === 1).length, skippedLevels: lv.some((l, i) => i > 0 && l - lv[i - 1] > 1) };
      rec.images = await p.evaluate(() => ({ total: document.images.length, missingAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length }));
      rec.lang = await p.evaluate(() => document.documentElement.lang || '(none)');
      rec.keyboard = await keyboard(p);
      await p.screenshot({ path: `shots/A11Y-${app.replace(/\s+/g, '')}-focus.png` });
      rec.keyboardSummary = { stopsReached: rec.keyboard.length, withVisibleFocus: rec.keyboard.filter(s => s.visibleFocus).length, unnamed: rec.keyboard.filter(s => !s.name).length };
    } catch (e) { rec.error = e.message.split('\n')[0]; }
    out.push(rec); console.log(app, rec.error || `${rec.axe.violations.length} rule violations; focus visible ${rec.keyboardSummary.withVisibleFocus}/${rec.keyboardSummary.stopsReached}; h1 ${rec.headingCheck.h1Count}`);
    await c.close();
  }

  // Form error identification: TaskFlow login submitted empty
  { const c = await b.newContext(); const p = await c.newPage();
    await p.goto('https://shi-task-management-system.vercel.app/login'); await p.click('button:has-text("Log in")'); await p.waitForTimeout(800);
    const f = await p.evaluate(() => [...document.querySelectorAll('input[name=email],input[name=password]')].map(i => {
      const ids = (i.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
      return { field: i.name, ariaInvalid: i.getAttribute('aria-invalid'), describedBy: ids.map(id => (document.getElementById(id) || {}).innerText).filter(Boolean),
               label: i.labels && i.labels[0] ? i.labels[0].innerText.trim() : (i.getAttribute('aria-label') || '(none)'), focused: document.activeElement === i };
    }));
    await p.screenshot({ path: 'shots/A11Y-TaskFlow-form-errors.png' });
    out.push({ app: 'TaskFlow', page: 'Login: empty submit (form error identification)', formErrors: f }); console.log('form errors', JSON.stringify(f)); await c.close(); }

  // Modal keyboard behaviour: TaskFlow "Invite member" dialog (owner session)
  if (fs.existsSync('owner-state.json')) {
    const c = await b.newContext({ storageState: 'owner-state.json', viewport: { width: 1366, height: 900 } }); const p = await c.newPage();
    await p.goto('https://shi-task-management-system.vercel.app/o/qa-test-workspace/settings/members'); await p.waitForTimeout(2500);
    const trigger = p.locator('button:has-text("Invite member")'); await trigger.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(800);
    const opened = await p.locator('[role=dialog]').count() > 0;
    const focusIn = await p.evaluate(() => !!document.activeElement.closest('[role=dialog]'));
    let stayedInside = true; for (let i = 0; i < 12; i++) { await p.keyboard.press('Tab'); if (!await p.evaluate(() => !!document.activeElement.closest('[role=dialog]'))) stayedInside = false; }
    const dlg = await p.evaluate(() => { const d = document.querySelector('[role=dialog]'); return { ariaModal: d && d.getAttribute('aria-modal'), labelled: !!(d && (d.getAttribute('aria-labelledby') || d.getAttribute('aria-label'))) }; });
    await p.screenshot({ path: 'shots/A11Y-TaskFlow-modal.png' });
    await p.keyboard.press('Escape'); await p.waitForTimeout(600);
    const closed = await p.locator('[role=dialog]').count() === 0;
    const focusBack = await p.evaluate(() => (document.activeElement.innerText || '').includes('Invite member'));
    const m = { opensWithKeyboard: opened, focusMovesIntoDialog: focusIn, focusTrappedWhileOpen: stayedInside, escapeCloses: closed, focusReturnsToTrigger: focusBack, ...dlg };
    out.push({ app: 'TaskFlow', page: 'Invite member dialog (modal keyboard behaviour)', modal: m }); console.log('modal', JSON.stringify(m)); await c.close();
  }
  fs.writeFileSync('results/accessibility.json', JSON.stringify(out, null, 1));
  await b.close();
})();
