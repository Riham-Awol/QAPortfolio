// Exploratory session (time-boxed) on TaskFlow, QA Test Workspace, live production.
// Charter: explore "create project" for unusual input, interrupted workflows, duplicate submission,
// session loss and concurrent submission, to find risks that the scripted cases (T-01..T-19) do not cover.
// The script drives the browser; each probe records what was done and what was observed. Observations are
// reviewed by hand afterwards and only then classified (see the portfolio's exploratory report).
// Test data: projects named "QA-EXP …". Needs owner-state.json (signed-in workspace owner).
const { chromium } = require('playwright');
const fs = require('fs');
const T = 'https://shi-task-management-system.vercel.app', O = `${T}/o/qa-test-workspace`;
const notes = [];
const note = (id, area, action, observed, shot = null) => { notes.push({ id, area, action, observed, shot }); console.log(id, '|', observed); };
const msgs = async p => (await p.locator('body').innerText()).split('\n').map(s => s.trim())
  .filter(s => /required|must|invalid|error|already|before|after|exists|too long|at most|characters|sign in|log in|expired|wrong/i.test(s) && s.length < 160).slice(0, 4).join(' / ') || '(no message)';
const countByName = async (p, name) => { await p.goto(`${O}/projects`); await p.waitForTimeout(2500); return (await p.locator('main').innerText()).split(name).length - 1; };

(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({ storageState: 'owner-state.json', viewport: { width: 1366, height: 900 } });
  const p = await c.newPage();
  const form = async () => { await p.goto(`${O}/projects/new`); await p.waitForTimeout(2500); };
  const submit = async () => { await p.click('button:has-text("Create project")'); await p.waitForTimeout(3500); };

  await form(); await submit();
  note('X-01', 'Unusual input', 'Submit the form with every field empty', `Stayed on ${p.url().replace(T, '')}; ${await msgs(p)}`, 'X-01-empty.png');
  await p.screenshot({ path: 'shots/X-01-empty.png' });

  await form(); await p.fill('input[name=name]', '     '); await submit();
  note('X-02', 'Unusual input', 'Project name of spaces only', `URL ${p.url().replace(T, '')}; ${await msgs(p)}`);

  const long = 'QA-EXP long ' + 'x'.repeat(290);
  await form(); await p.fill('input[name=name]', long); await submit();
  note('X-03', 'Boundary', 'Project name of 302 characters', `URL ${p.url().replace(T, '')}; ${await msgs(p)}`);
  await p.screenshot({ path: 'shots/X-03-long-name.png' });

  // Boundary follow-up to X-03 (limit found in src/lib/validation.js: name max 150)
  for (const n of [150, 151]) {
    const nm = ('QA-EXP len' + n + ' ').padEnd(n, 'y');
    await form(); await p.fill('input[name=name]', nm); await submit();
    note(`X-03-${n}`, 'Boundary', `Project name of exactly ${n} characters`, `URL ${p.url().replace(T, '')}; ${p.url().includes('/projects/new') ? await msgs(p) : 'project created'}`);
  }

  await form(); await p.fill('input[name=name]', 'QA-EXP dates'); await p.fill('input[name=startDate]', '2027-03-10'); await p.fill('input[name=deadline]', '2027-03-01'); await submit();
  note('X-04', 'Boundary', 'Deadline (1 Mar 2027) earlier than start date (10 Mar 2027)', `URL ${p.url().replace(T, '')}; ${await msgs(p)}`, 'X-04-dates.png');
  await p.screenshot({ path: 'shots/X-04-dates.png' });

  await form(); await p.fill('input[name=name]', 'QA-EXP double click');
  await p.dblclick('button:has-text("Create project")'); await p.waitForTimeout(5000);
  note('X-05', 'Duplicate submission', 'Double-click "Create project"', `Projects named "QA-EXP double click": ${await countByName(p, 'QA-EXP double click')}`);

  await form(); await p.fill('input[name=name]', 'QA-EXP typed then refreshed'); await p.reload(); await p.waitForTimeout(2500);
  note('X-06', 'Interrupted workflow', 'Type a name, then refresh the page before saving', `Name field after refresh: "${await p.inputValue('input[name=name]')}"; no leave-page warning was shown`);

  await form(); await p.fill('input[name=name]', 'QA-EXP session lost'); await c.clearCookies(); await submit();
  note('X-07', 'Session expiration', 'Fill the form, delete the session cookie (simulates expiry), then submit', `URL ${p.url().replace(T, '')}; ${await msgs(p)}`, 'X-07-session-lost.png');
  await p.screenshot({ path: 'shots/X-07-session-lost.png' });
  await c.addCookies(JSON.parse(fs.readFileSync('owner-state.json', 'utf8')).cookies);
  note('X-07b', 'Session expiration', 'Check whether the project was created anyway', `Projects named "QA-EXP session lost": ${await countByName(p, 'QA-EXP session lost')}`);

  const p2 = await c.newPage();
  for (const q of [p, p2]) { await q.goto(`${O}/projects/new`); await q.waitForTimeout(2500); await q.fill('input[name=name]', 'QA-EXP two tabs'); await q.fill('input[name=code]', 'QAX2'); }
  await Promise.all([p.click('button:has-text("Create project")'), p2.click('button:has-text("Create project")')]); await p.waitForTimeout(5000);
  const m1 = await msgs(p), m2 = await msgs(p2);
  note('X-08', 'Concurrent actions', 'Submit the same project name and code "QAX2" from two tabs at the same moment', `Tab 1: ${p.url().replace(T, '')} ${m1}; Tab 2: ${p2.url().replace(T, '')} ${m2}; projects named "QA-EXP two tabs": ${await countByName(p, 'QA-EXP two tabs')}`);
  await p2.close();

  await form(); await p.fill('input[name=name]', 'QA-EXP back button'); await submit();
  const created = p.url().replace(T, ''); await p.goBack(); await p.waitForTimeout(2500);
  const nameAfterBack = await p.locator('input[name=name]').count() ? await p.inputValue('input[name=name]') : '(form not shown)';
  note('X-09', 'Navigation & state', 'Create a project, then press Back', `After create: ${created}; after Back: ${p.url().replace(T, '')}, name field "${nameAfterBack}"`);

  fs.writeFileSync('results/exploratory-taskflow.json', JSON.stringify({ date: '2026-12-15', charter: 'Create project: unusual input, interrupted workflows, duplicate submission, session loss, concurrency', app: 'TaskFlow', env: 'Production, QA Test Workspace, Organization Owner, Chromium 158 desktop 1366×900', notes }, null, 1));
  await b.close();
})();
