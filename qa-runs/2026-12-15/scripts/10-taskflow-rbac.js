// Role-based access control checks on TaskFlow (live production), QA Test Workspace.
// Test users were invited by the workspace owner with example.com addresses (no real inboxes).
// Needs: owner-state.json (signed-in owner session), invites.json (invitation links, step "accept" only),
//        RBAC_PASSWORD env var for the test users. No password is stored in this repository.
// Usage: node 10-taskflow-rbac.js accept   → accepts the invitations and saves one session per role
//        node 10-taskflow-rbac.js matrix   → direct-URL access matrix, UI controls, cross-organization check
//        node 10-taskflow-rbac.js change   → role change (Developer → Viewer) on a live session, then sign-out
const { chromium } = require('playwright');
const fs = require('fs');
const T = 'https://shi-task-management-system.vercel.app';
const ORG = 'qa-test-workspace', O = `${T}/o/${ORG}`;
const OTHER_ORG = 'northwind-digital';                 // a different organization on the same deployment
const PW = process.env.RBAC_PASSWORD;
const ROLES = { admin: 'Admin', pm: 'Project Manager', dev: 'Developer', viewer: 'Viewer', client: 'Client' };
const step = process.argv[2];
const out = f => `results/${f}`, shot = f => `shots/${f}`;
fs.mkdirSync('results', { recursive: true }); fs.mkdirSync('shots', { recursive: true }); fs.mkdirSync('states', { recursive: true });
const project = fs.existsSync('purl.txt') ? fs.readFileSync('purl.txt', 'utf8').trim().replace(T, '') : null;

// Pages and the permission each one needs, from src/lib/permissions.js (expected behaviour)
const PAGES = [
  ['Dashboard', '/dashboard', null],
  ['Projects list', '/projects', 'project.view'],
  ['QA project (not a member)', project && project.replace(`/o/${ORG}`, ''), 'project.view_all'],
  ['Create project', '/projects/new', 'project.create'],
  ['Members & invitations', '/settings/members', 'member.manage'],
  ['Roles & permissions', '/settings/roles', 'role.manage'],
  ['Finance', '/finance', 'finance.view'],
  ['Executive dashboard', '/executive', 'executive.view'],
  ['Audit trail', '/audit', 'audit.view'],
];
const GRANTS = {
  owner: 'ALL', admin: 'ALL',
  pm: ['project.view', 'project.view_all', 'project.create', 'project.edit', 'finance.view', 'executive.view'],
  dev: ['project.view'], viewer: ['project.view', 'project.view_all'], client: [],
};
const expected = (role, perm) => role === 'client' ? 'Redirected to client portal' : (!perm || GRANTS[role] === 'ALL' || GRANTS[role].includes(perm)) ? 'Allowed' : 'Denied';

async function observe(p, url) {
  const r = await p.goto(url, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(2500);
  const final = p.url().replace(T, ''), text = (await p.locator('body').innerText()).slice(0, 3000);
  let result;
  if (/\/login/.test(final)) result = 'Redirected to login';
  else if (/\/portal\//.test(final) && !url.includes('/portal/')) result = 'Redirected to client portal';
  else if (r.status() === 404 || /could not be found|not found|404/i.test(text.slice(0, 600))) result = 'Denied (404 page)';
  else if (/You don.t have access/i.test(text)) result = "Denied (\"You don't have access\")";
  else if (final.split('?')[0] !== url.replace(T, '').split('?')[0]) result = `Redirected to ${final}`;
  else result = 'Allowed';
  return { status: r.status(), final, result };
}

(async () => {
  const b = await chromium.launch();
  if (step === 'accept') {
    const L = JSON.parse(fs.readFileSync('invites.json', 'utf8'));
    for (const [k, role] of Object.entries(ROLES)) {
      const c = await b.newContext({ viewport: { width: 1366, height: 900 } }); const p = await c.newPage();
      await p.goto(L[k]); await p.fill('input[name=name]', `QA ${role}`); await p.fill('input[name=password]', PW);
      await p.click('button:has-text("Create account")'); await p.waitForTimeout(7000);
      console.log(role, '→', p.url().replace(T, ''));
      await p.screenshot({ path: shot(`RB-01-accepted-${k}.png`) });
      await c.storageState({ path: `states/${k}.json` }); await c.close();
    }
  }
  if (step === 'matrix') {
    const rows = [];
    for (const k of ['owner', 'admin', 'pm', 'dev', 'viewer', 'client']) {
      const c = await b.newContext({ storageState: k === 'owner' ? 'owner-state.json' : `states/${k}.json`, viewport: { width: 1366, height: 900 } });
      const p = await c.newPage();
      for (const [name, path, perm] of PAGES) {
        if (!path) continue;
        const o = await observe(p, O + path);
        rows.push({ role: k, page: name, path: `/o/${ORG}` + path, permission: perm, expected: expected(k, perm), observed: o.result, http: o.status, final: o.final });
        if (['Create project', 'Members & invitations', 'Finance'].includes(name)) await p.screenshot({ path: shot(`RB-02-${k}-${path.replace(/\W+/g, '-').replace(/^-|-$/g, '')}.png`) });
      }
      // UI controls on the projects list
      await p.goto(O + '/projects'); await p.waitForTimeout(2500);
      const newBtn = await p.locator('a:has-text("New project"), button:has-text("New project")').count();
      rows.push({ role: k, page: 'Projects list: "New project" control', path: `/o/${ORG}/projects`, permission: 'project.create', expected: k === 'client' ? 'Hidden' : expected(k, 'project.create') === 'Allowed' ? 'Visible' : 'Hidden', observed: k === 'client' ? 'n/a (redirected to portal)' : newBtn ? 'Visible' : 'Hidden', http: null, final: p.url().replace(T, '') });
      // Organization isolation: a project list in another organization
      const x = await observe(p, `${T}/o/${OTHER_ORG}/projects`);
      rows.push({ role: k, page: 'Other organization (isolation)', path: `/o/${OTHER_ORG}/projects`, permission: 'membership', expected: 'Denied', observed: x.result, http: x.status, final: x.final });
      if (k === 'viewer') await p.screenshot({ path: shot('RB-03-viewer-other-org.png') });
      if (k === 'client') { const q = await observe(p, `${T}/portal/${ORG}`); rows.push({ role: k, page: 'Client portal', path: `/portal/${ORG}`, permission: 'client role', expected: 'Allowed', observed: q.result, http: q.status, final: q.final }); await p.screenshot({ path: shot('RB-04-client-portal.png') }); }
      await c.close();
    }
    // Signed out
    const c = await b.newContext(); const p = await c.newPage();
    for (const [name, path] of [['Dashboard', '/dashboard'], ['Members & invitations', '/settings/members']]) {
      const o = await observe(p, O + path);
      rows.push({ role: 'signed out', page: name, path: `/o/${ORG}` + path, permission: 'session', expected: 'Redirected to login', observed: o.result, http: o.status, final: o.final });
    }
    fs.writeFileSync(out('rbac.json'), JSON.stringify(rows, null, 1));
    const bad = rows.filter(r => !r.observed.startsWith(r.expected) && r.observed !== 'n/a (redirected to portal)');
    console.log(rows.length, 'checks;', bad.length, 'differ from expected'); bad.forEach(r => console.log(' ', r.role, r.page, 'expected', r.expected, 'observed', r.observed));
  }
  if (step === 'change') {
    const log = [];
    const dc = await b.newContext({ storageState: 'states/dev.json', viewport: { width: 1366, height: 900 } }); const dp = await dc.newPage();
    const before = await observe(dp, O + '/dashboard');
    log.push({ check: 'Developer session before role change: dashboard', observed: before.result });
    // Owner changes the Developer's role to Viewer
    const oc = await b.newContext({ storageState: 'owner-state.json', viewport: { width: 1366, height: 900 } }); const op = await oc.newPage();
    await op.goto(O + '/settings/members'); await op.waitForTimeout(2500);
    const row = op.locator('tr', { hasText: 'qa.rbac.dev.1215@example.com' });
    await row.locator('button[aria-label="Edit member"]').click(); await op.waitForTimeout(1200);
    const d = op.locator('[role=dialog]'); await d.locator('select[name=roleId]').selectOption({ label: 'Viewer' });
    await d.locator('button[type=submit]').click(); await op.waitForTimeout(3000);
    await op.screenshot({ path: shot('RB-05-role-changed-to-viewer.png') });
    log.push({ check: 'Owner changed qa.rbac.dev to Viewer', observed: /Viewer/.test(await row.innerText()) ? 'Role shows Viewer' : 'Role not updated' });
    // Same, still signed-in Developer session: a page the old role allowed and the new role does not
    const nv = await observe(dp, O + '/projects');
    const btn = await dp.locator('a:has-text("New task"), button:has-text("New task"), a:has-text("New project"), button:has-text("New project")').count();
    log.push({ check: 'Existing session after change: projects list', observed: nv.result });
    const vp = project ? await observe(dp, T + project) : null;
    if (vp) log.push({ check: 'Existing session after change: QA project (Viewer has view-all, Developer did not)', observed: vp.result });
    await dp.screenshot({ path: shot('RB-06-session-after-role-change.png') });
    // Sign out, then try the back button and a direct URL
    await dp.goto(O + '/dashboard'); await dp.waitForTimeout(1500);
    const menu = dp.locator('button:has-text("QA Developer")').first(); if (await menu.count()) { await menu.click(); await dp.waitForTimeout(600); }
    const so = dp.locator('[role=menuitem]:has-text("Sign out")').first();
    if (await so.count()) { await so.click(); await dp.waitForTimeout(3000); log.push({ check: 'Sign out', observed: `landed on ${dp.url().replace(T, '')}` });
      await dp.goBack(); await dp.waitForTimeout(2500); log.push({ check: 'Back button after sign out', observed: `URL ${dp.url().replace(T, '')}` });
      const after = await observe(dp, O + '/dashboard'); log.push({ check: 'Direct URL after sign out', observed: after.result });
      // The cookie saved before sign-out must no longer work (server-side session end)
      const rc = await b.newContext({ storageState: 'states/dev.json' }); const rp = await rc.newPage();
      await rp.goto(O + '/dashboard'); await rp.waitForTimeout(2500);
      log.push({ check: 'Session cookie saved before sign-out, reused after sign-out', observed: /\/login/.test(rp.url()) ? 'Rejected: redirected to login' : 'Still accepted: ' + rp.url().replace(T, '') });
      await rc.close();
    } else log.push({ check: 'Sign out', observed: 'Sign-out control not found by the script' });
    // Restore the role
    await op.goto(O + '/settings/members'); await op.waitForTimeout(2500);
    await op.locator('tr', { hasText: 'qa.rbac.dev.1215@example.com' }).locator('button[aria-label="Edit member"]').click(); await op.waitForTimeout(1200);
    await op.locator('[role=dialog] select[name=roleId]').selectOption({ label: 'Developer' }); await op.locator('[role=dialog] button[type=submit]').click(); await op.waitForTimeout(2500);
    log.push({ check: 'Role restored to Developer', observed: 'done' });
    fs.writeFileSync(out('rbac-role-change.json'), JSON.stringify(log, null, 1)); console.log(log);
  }
  await b.close();
})();
