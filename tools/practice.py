"""QA-in-practice page (exploratory, triage, roles, accessibility, DevTools, environment record),
the freelance services page, and the extra downloadable reports and templates.

Everything marked as a result is read from qa-runs/2026-12-15/results/*.json (the follow-up
session of 15 Dec 2026, scripts 10–14). Anything illustrative is labelled as a sample.
"""
import csv, json, os

R = "qa-runs/2026-12-15/results/"

def load(root, name):
    return json.load(open(os.path.join(root, R + name + ".json"), encoding="utf-8"))

ROLE_NAME = {"owner": "Owner", "admin": "Admin", "pm": "Project Manager", "dev": "Developer", "viewer": "Viewer", "client": "Client", "signed out": "Signed out"}
SHORT = {"Allowed": "Allowed", "Denied": "Denied", "Denied (\"You don't have access\")": "Denied: message", "Denied (404 page)": "Denied: 404 page",
         "Redirected to login": "To sign-in", "Redirected to client portal": "To client portal", "Visible": "Visible", "Hidden": "Hidden",
         "n/a (redirected to portal)": "To client portal"}

def rbac_rows(root):
    """Expected vs observed per role and page. The script's expected value for Developer → Finance was taken from
    finance.view only; the Finance layout also admits expense.submit users to "My expenses", so that row's
    expectation is corrected here and the defect is the error page on arrival (BUG-08)."""
    rows = []
    for x in load(root, "rbac"):
        exp, obs = x["expected"], x["observed"]
        if x["role"] == "dev" and x["page"] == "Finance":
            exp_s, obs_s, ok = "My expenses page", "Error page (BUG-08)", False
        else:
            exp_s, obs_s = SHORT.get(exp, exp), SHORT.get(obs, obs)
            ok = (exp == obs or (exp == "Denied" and obs.startswith("Denied")) or (exp == "Hidden" and obs.startswith("n/a (redirected")))
        rows.append(dict(role=x["role"], role_name=ROLE_NAME[x["role"]], page=x["page"], path=x["path"], permission=x["permission"],
                         expected=exp_s, observed=obs_s, match=ok, http=x["http"]))
    return rows

def build(H, root):
    esc, tile, ext, head, page_head, page, sev, label, svg = H.esc, H.tile, H.ext, H.head, H.page_head, H.page, H.sev, H.label, H.svg
    BUGS = H.BUGS
    bug = {b["id"]: b for b in BUGS}
    RB = rbac_rows(root); RC = load(root, "rbac-role-change"); INV = load(root, "expenses-investigation")
    AX = load(root, "accessibility"); XP = load(root, "exploratory-taskflow"); DT = load(root, "devtools")
    matched = sum(r["match"] for r in RB)
    roles = list(dict.fromkeys(r["role"] for r in RB)); pages = list(dict.fromkeys(r["page"] for r in RB))
    T = "taskflow/"
    stat = lambda n, t: f'<div class="stat"><b>{n}</b><span>{t}</span></div>'
    table = lambda hd, rows, cls="": f'<div class="table-wrap"><table class="{cls}"><thead><tr>{"".join(f"<th>{h}</th>" for h in hd)}</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>"
    real = '<span class="tagline real">Real result · 15 Dec 2026</span>'
    sample = '<span class="tagline sample">Illustrative sample · not from a real project</span>'

    # ------------------------------------------------------------------ 1 exploratory
    outcome = {"X-01": ("As expected", "pass"), "X-02": ("As expected", "pass"), "X-03": ("Misleading message (see BUG-09)", "block"), "X-03-150": ("As expected", "pass"),
               "X-03-151": ("Defect: BUG-09", "fail"), "X-04": ("As expected", "pass"), "X-05": ("As expected: one project", "pass"),
               "X-06": ("Observation: no unsaved-changes warning", "block"), "X-07": ("Needs further investigation", "block"), "X-07b": ("As expected: nothing saved", "pass"),
               "X-08": ("Needs further investigation", "block"), "X-09": ("As expected", "pass")}
    xrows = [(n["id"], esc(n["area"]), esc(n["action"]), esc(n["observed"]), f'<span class="label {outcome[n["id"]][1]}">{outcome[n["id"]][0]}</span>') for n in XP["notes"]]
    techniques = [
        ("Unusual input", "Empty fields, spaces only, very long text", "X-01, X-02, X-03"),
        ("Boundary values", "Exactly at, one under and one over a limit", "X-03-150 / X-03-151 found BUG-09; X-04 dates"),
        ("Duplicate submission", "Double-click, repeated submit", "X-05"),
        ("Interrupted workflow", "Refresh or leave in the middle of a form", "X-06"),
        ("Session expiration", "Remove the session, then act", "X-07"),
        ("Concurrent actions", "Same action from two tabs at once", "X-08"),
        ("Navigation & state", "Back, forward, bookmarks after an action", "X-09; sign-out + Back in the role session"),
        ("Role switching", "Change a user's role while they are signed in", "Role-based access session (below)"),
        ("Error handling", "Force errors and read what the user is told", "X-07 message; BUG-08 error page"),
    ]
    b9 = bug["BUG-09"]
    exp_html = f"""
<section id="exploratory"><div class="wrap">
 {head("01 · Exploratory testing", "Exploratory testing <em>in practice</em>", "Exploratory testing means learning the application, designing tests and running them at the same time, guided by a charter instead of a script. Notes are taken as I go, and anything surprising is investigated on the spot.")}
 <div class="grid g2">
  <div class="slide"><h3>Techniques I use</h3>{table(["Technique", "What I try", "Where it was used"], [(a, esc(b), esc(c)) for a, b, c in techniques], "mini")}</div>
  <div class="slide"><h3>How a session runs</h3><ol class="tight">
   <li>Write a one-line charter: <i>explore X with Y to discover Z</i></li>
   <li>Agree the environment, account and data; note what must not be touched</li>
   <li>Explore, keeping timestamped notes and screenshots</li>
   <li>Re-run anything odd at least twice and vary one thing at a time</li>
   <li>Sort every note: as expected, defect, observation or needs investigation</li>
   <li>Write the session report and the defect reports</li></ol>
   <p class="small muted">In this session each probe was scripted with Playwright so it can be repeated exactly, and every result was checked against its screenshot by hand.</p></div>
 </div>
 <article class="slide report" id="exploratory-report"><div class="slide-top"><span>Exploratory session report</span>{real}</div>
  <h3 class="deck-h">TaskFlow · “Create project” under stress</h3>
  <div class="rep-grid">
   <div><h4>1 · Application & environment</h4><p>{esc(XP["env"])}. URL {ext("https://shi-task-management-system.vercel.app", "shi-task-management-system.vercel.app")}.</p></div>
   <div><h4>2 · Objective (charter)</h4><p>{esc(XP["charter"])}.</p></div>
   <div><h4>3 · Areas explored</h4><p>{esc(", ".join(dict.fromkeys(n["area"] for n in XP["notes"])))}.</p></div>
   <div><h4>4 · Approach</h4><p>12 probes, each a small scripted experiment on the live site, with a screenshot where the screen mattered. Boundary probes were added after the 302-character name gave a surprising message.</p></div>
   <div><h4>5 · Issues found</h4><p>1 defect (<a href="defects.html#BUG-09">BUG-09</a>), 1 observation (X-06) and 2 items that need further investigation (X-07, X-08).</p></div>
   <div><h4>6 · Steps to reproduce (BUG-09)</h4><ol class="tight">{"".join(f"<li>{s}</li>" for s in b9["steps"])}</ol></div>
   <div><h4>7 · Expected vs actual</h4><p><b>Expected:</b> {esc(b9["expected"])}</p><p><b>Actual:</b> {esc(b9["actual"])}</p></div>
   <div><h4>8 · Severity & impact</h4><p>{sev(b9["severity"])} {b9["priority"]}. {esc(b9["impact"])}</p></div>
   <div><h4>9 · Evidence</h4><div class="ev-row">{tile(T + "X-03-151-chars.jpg", "X-03-151: 151-character name rejected with “Required”", "151 chars")}{tile(T + "X-04-dates.jpg", "X-04: deadline before start date rejected with a clear message", "Dates")}{tile(T + "X-07-session-lost.jpg", "X-07: session removed, then submit: sign-in page with “Network error”", "Session")}</div></div>
   <div><h4>10 · Recommendations</h4><ul class="tight"><li>Show “Name must be 150 characters or fewer” and add <code>maxlength</code> to the field (BUG-09)</li><li>After session loss, say “Your session has ended” instead of “Network error”, and keep the typed form (X-07)</li><li>Show a message when a duplicate project is refused in a second tab (X-08)</li><li>Warn before leaving a form with unsaved text (X-06)</li></ul></div>
  </div>
  <details class="tv"><summary>All 12 session notes</summary>{table(["ID", "Area", "Action", "Observed", "Outcome"], xrows)}</details>
  <p class="small">Raw notes: {ext(H.GH + "/blob/main/" + R + "exploratory-taskflow.json", "exploratory-taskflow.json")} · Script: {ext(H.GH + "/blob/main/qa-runs/2026-12-15/scripts/13-taskflow-exploratory.js", "13-taskflow-exploratory.js")} · <a href="assets/docs/Exploratory-Session-Report.pdf" target="_blank" rel="noopener">PDF report</a></p>
 </article>
</div></section>"""

    # severity, priority, impact and retest: taken from the defect records and case studies only; nothing is marked fixed
    blink = lambda i: f'<a href="defects.html#{i}">{i}</a>'
    assert all(b["status"] == "New" for b in BUGS), "a defect changed status: update the retest text on QA in practice"
    dec_rows = [(f"<b>{blink(i)}</b><br><small>{esc(bug[i]['project'])}</small>", f"<b>{bug[i]['severity']}</b>: {esc(bug[i]['why'].split(': ', 1)[-1])}", f"<b>{bug[i]['priority']}</b>", esc(bug[i]["impact"]))
                for i in ["BUG-01", "BUG-02", "BUG-03", "BUG-05"]]
    ret_rows = [(blink(c["bug"]), esc(c["project"]), esc(c["retest"])) for c in H.C.CASES if c.get("bug")]
    decide_html = f"""<h3 class="subhead">Severity, priority and user impact</h3>
 <p class="small muted">Severity is how badly users are hurt; priority is the order in which to fix. I set them separately, so BUG-03 is Medium severity but P1. One recorded defect per severity level:</p>
 {table(["Defect", "Severity and why", "Priority", "User impact"], dec_rows, "mini tri-dec")}
 <h3 class="subhead">Retest and regression after a fix</h3>
 <p class="small muted">No fix has been deployed for any of the {len(BUGS)} defects, so none has been retested and none is marked as fixed. The retest is planned in advance; after it passes, I re-run the <a href="docs/Regression-Checklist.html">regression checklist</a> so the fix does not break something that worked before.</p>
 {table(["Defect", "Project", "Planned retest (not yet run)"], ret_rows, "mini")}"""

    # ------------------------------------------------------------------ 2 triage
    CLS = [("Confirmed defect", "Reproduced, isolated, and the application behaves against its requirement. Only now is it reported as a bug."),
           ("Environment blocker", "The test environment (network, machine, browser setup) stops the test; the app itself may be fine."),
           ("Access blocker", "Missing or invalid accounts, roles or invitations stop the test."),
           ("Configuration issue", "A setting (deploy, CSP, environment variable, feature flag) causes the behaviour; may or may not be a defect."),
           ("External dependency issue", "A third-party service (API, CDN, payment provider) fails or is slow."),
           ("Unable to reproduce", "Several careful attempts with the reported conditions do not show the problem. Kept open with what was tried."),
           ("Needs further investigation", "Something is wrong or unclear, but the evidence is not enough to call it a defect yet.")]
    inv = lambda d, extra="": f"""<article class="slide tri" id="{d['id']}"><div class="slide-top"><span class="cls-chip">{d['cls']}</span>{d['tag']}</div>
<h3>{d['title']}</h3><dl class="kv">
<dt>Description</dt><dd>{d['desc']}</dd><dt>Reproduction attempts</dt><dd>{d['attempts']}</dd><dt>Environment</dt><dd>{d['env']}</dd>
<dt>Reproducible?</dt><dd>{d['repro']}</dd><dt>Investigation</dt><dd>{d['inv']}</dd><dt>Classification</dt><dd><b>{d['cls']}</b></dd><dt>Conclusion</dt><dd>{d['concl']}</dd></dl>{extra}</article>"""
    tf_env = "TaskFlow production, Chromium 158, desktop 1366×900, 15 Dec 2026"
    dev_att = sum(len(x["attempts"]) for x in INV if x["role"] == "dev"); oth_att = sum(len(x["attempts"]) for x in INV if x["role"] != "dev")
    TRI = [
     dict(id="tri-bug08", cls="Confirmed defect", tag=real, title="Developer gets an error page on Finance / My expenses",
          desc="While checking role access, the Developer's Finance link opened a page that said “Something went sideways. Unexpected error”.",
          attempts=f"{dev_att} attempts as Developer (3 × the Finance link, 3 × the direct “My expenses” URL); {oth_att} attempts as Owner, Project Manager and Viewer.",
          env=tf_env + "; invited Developer test user", repro=f"Yes: {dev_att} of {dev_att} for Developer, same error reference 2226891792 each time; 0 of {oth_att} for the other roles.",
          inv="The document itself returned HTTP 200 and no network request failed; the console showed “Minified React error #441”, so the server-rendered page threw. Owner and Project Manager see the page, Viewer gets the proper “no access” message. The Finance layout admits users with <i>expense.submit</i> to “My expenses”, so the Developer is meant to see the page. Code review points at a query that filters a required column by <code>null</code> (suspected, not confirmed: no server logs).",
          concl='A real defect limited to roles without “view all projects”. Reported as <a href="defects.html#BUG-08">BUG-08</a> (Major, P1).'),
     dict(id="tri-bug01", cls="Confirmed defect", tag=real, title="Nobody can sign in to BevSupply",
          desc="Sign-in with any address shows a generic error.", attempts="UI attempts in the main cycle (E-04, E-10), four API requests, and a repeat in the DevTools session the same day.",
          env="BevSupply production, Chromium 158; API called directly with Python", repro="Yes, every attempt.",
          inv="The sign-in request returns HTTP 500 <code>{\"success\":false,\"message\":\"Internal server error\"}</code>. Requests rejected before the database (400 validation, 401 missing token) answer correctly; every request that needs the database returns 500; the health check says OK because it does not check the database.",
          concl='Confirmed defect: <a href="defects.html#BUG-01">BUG-01</a> (Critical, P0). The database cause is <b>suspected</b>: there is no server or database access to confirm it.'),
     dict(id="tri-demo", cls="Access blocker", tag=real, title="TaskFlow demo accounts are rejected on production",
          desc="The project README lists demo users for every role (for example the Owner and Developer accounts at <code>northwind.test</code>). Signing in with them on the live site fails.",
          attempts="Sign-in attempted with the documented demo accounts.", env=tf_env, repro="Yes: “Incorrect email or password.”",
          inv="The README says the accounts are created by the database seed script. Production was not seeded with them, so the message is correct behaviour for unknown users.",
          concl="Not a defect. It blocked role testing, so five test users were invited from the Owner account (example.com addresses) and roles were tested with them.", ),
     dict(id="tri-archive", cls="Environment blocker", tag=real, title="CineVault posters fail to load in the test browser",
          desc="12 requests for poster images failed on the CineVault home page and the console showed 12 errors.",
          attempts="Home page loaded in the DevTools capture session.", env="CineVault production, Chromium 158, through the test network's allow-list proxy",
          repro="Yes, in the test environment.", inv="All 12 failed requests go to <code>archive.org</code> and fail with <code>ERR_TUNNEL_CONNECTION_FAILED</code>: the proxy of the test network refuses that host. No request to CineVault's own server failed.",
          concl="Classified as a limitation of my test environment, not an app defect. Before calling it anything else it would need to be retested from an open network; if posters failed there, it would become an external dependency issue."),
     dict(id="tri-csp", cls="Configuration issue", tag=real, title="Yora Beauty blocks the accessibility test script",
          desc="The automated accessibility check could not start on Yora Beauty.", attempts="First run of the accessibility script: the injection failed on Yora Beauty only.", env="Yora Beauty production, Chromium 158",
          repro="Yes.", inv="The site's Content-Security-Policy refuses inline and injected scripts, which is how axe-core is added to a page. This is the policy doing its job.",
          concl="Not a defect. The check was run with CSP bypassed in the test browser only, and that is stated next to every result."),
     dict(id="tri-x07", cls="Needs further investigation", tag=real, title="“Network error” after the session ends during a form",
          desc="With the session cookie removed (to simulate expiry), submitting the Create project form went to the sign-in page with a “Network error. Please try again.” toast.",
          attempts="One scripted attempt plus a check that nothing was saved.", env=tf_env, repro="Seen once; not yet repeated with a real expired session.",
          inv="The project was not created, which is correct. The message is misleading, but a deleted cookie is not exactly the same as a session that expires on the server.",
          concl="Not reported as a defect yet. Next step: wait for a real session expiry (or ask the developer for the session length) and repeat."),
     dict(id="tri-x08", cls="Needs further investigation", tag=real, title="Two tabs submit the same project at the same moment",
          desc="Two tabs submitted the same name and code. One project was created; the second tab stayed on the form with no message.",
          attempts="One attempt.", env=tf_env, repro="Not yet repeated.", inv="No duplicate data was created, which is the important part. Whether the missing message is a defect depends on how duplicates are meant to be reported.",
          concl="Repeat several times and check the expected behaviour with the developer before reporting."),
    ]
    SAMPLES = [
     dict(id="tri-s1", cls="Unable to reproduce", tag=sample, title="Sample: “Checkout freezes on my phone”",
          desc="A user report says the checkout button does nothing on a phone.", attempts="5 attempts on two emulated phones, slow 3G throttling, signed-in and guest, two different carts.",
          env="Staging, Chrome emulation of two phones, cleared storage", repro="No, 0 of 5.",
          inv="Console and network were clean on every attempt. The report did not say which browser, cart contents or time.",
          concl="Recorded as unable to reproduce, with the attempts listed; asked the reporter for browser, device, time and a screenshot. Not closed."),
     dict(id="tri-s2", cls="External dependency issue", tag=sample, title="Sample: payment page slow every evening",
          desc="The payment step takes over 20 seconds at some times of day.", attempts="Timed the step 10 times across a day.", env="Staging with the payment provider's sandbox",
          repro="Yes, 6 of 10, all in the evening.", inv="In the Network panel the delay is the request to the provider's sandbox; the app's own API answers in under a second.",
          concl="External dependency issue: reported to the team with timings so they can raise it with the provider and add a timeout message for users."),
    ]
    tri_html = f"""
<section id="triage" class="band"><div class="wrap">
 {head("02 · Bug investigation & issue triage", "Is it really <em>a bug?</em>", "Not every failure is a defect. Before I report a bug I reproduce it, change one thing at a time, and check whether the cause is the application, the environment, the account or a third party. An issue is called a confirmed defect only when the evidence supports it.")}
 <div class="slide"><h3>Classifications I use</h3>{table(["Classification", "Meaning"], [(f"<b>{a}</b>", b) for a, b in CLS], "mini")}</div>
 <h3 class="subhead">Real investigations</h3>
 <div class="grid g2 tri-grid">{"".join(inv(d) for d in TRI)}</div>
 {decide_html}
 <div class="btns tri-dl"><a class="btn primary" href="{H.SAMPLE_BUG}" download>Download Sample Bug Report</a><a class="btn" href="defects.html">All bug reports</a></div>
 <p class="small muted">The PDF is a real defect from this run (BUG-02, BevSupply bulk pricing) written up as a full bug report with screenshot evidence.</p>
 <h3 class="subhead">Samples</h3>
 <p class="small muted">The two cards below are written examples that show the method for classifications that did not come up in my recorded work. They are not results.</p>
 <div class="grid g2 tri-grid">{"".join(inv(d) for d in SAMPLES)}</div>
</div></section>"""

    # ------------------------------------------------------------------ 3 roles
    cell = lambda r: f'<td class="{"ok" if r["match"] else "bad"}" title="Expected: {esc(r["expected"])} · Observed: {esc(r["observed"])}"><span class="exp">{esc(r["expected"])}</span><span class="obs">{"✓" if r["match"] else "✕"} {esc(r["observed"])}</span></td>'
    by = {(r["role"], r["page"]): r for r in RB}
    perm = {r["page"]: r["permission"] for r in RB if r["role"] == "owner"}
    mrows = "".join(f'<tr><th scope="row">{esc(p)}<small>{esc(perm.get(p, ""))}</small></th>' + "".join(cell(by[(ro, p)]) if (ro, p) in by else "<td>—</td>" for ro in roles) + "</tr>" for p in pages)
    matrix = f'<div class="table-wrap"><table class="matrix"><thead><tr><th>Page / action<small>permission checked</small></th>{"".join(f"<th>{ROLE_NAME[r]}</th>" for r in roles)}</tr></thead><tbody>{mrows}</tbody></table></div>'
    rc_rows = [(i, esc(x["check"]), esc(x["observed"])) for i, x in enumerate(RC, 1)]
    tested = [("Login and logout", "Tested", "Each test user signed in; sign-out lands on the sign-in page"),
              ("Dashboard per role", "Tested", "All internal roles reach their dashboard; Client is sent to the portal"),
              ("Restricted pages", "Tested", "Members, roles, finance, executive and audit pages per role"),
              ("Direct URL access", "Tested", "Every page was opened by typing its URL, not only through menus"),
              ("Restricted actions", "Partly", "“New project” control visibility and the create-project page; other buttons not checked"),
              ("Edit and delete permissions", "Not tested", "No edit or delete actions were attempted per role"),
              ("Organization isolation", "Tested", "Another organization's URL returns a 404 page for every role"),
              ("Session handling", "Tested", "Back button and direct URL after sign-out; old session cookie reused"),
              ("Access after a role change", "Tested", "Developer changed to Viewer while signed in")]
    st = lambda s: label("Passed").replace("Passed", "Tested") if s == "Tested" else f'<span class="label block">{s}</span>'
    rbac_html = f"""
<section id="rbac"><div class="wrap">
 {head("03 · Role-based access control", "Who can see <em>what</em>", "TaskFlow has nine organization roles defined in its code. Before testing I read the permission table in the source and the README, wrote the expected access for each role, and then checked what the live application actually did.")}
 <div class="stats mini-stats">{stat(len(RB), "access checks across 6 roles and signed-out")}{stat(f"{matched}/{len(RB)}", "matched the expected behaviour")}{stat(len(RB) - matched, "difference: reported as BUG-08")}{stat(len(RC), "steps in the role-change and session test")}</div>
 <div class="grid g2">
  <div class="slide"><h3>Roles: requested vs available</h3><p class="small">The brief named Admin, Manager, Employee and Client. TaskFlow's closest roles were tested:</p>
   {table(["Brief", "TaskFlow role tested"], [("Admin", "Owner and Admin"), ("Manager", "Project Manager"), ("Employee", "Developer (and Viewer, read-only)"), ("Client", "Client (portal user)")], "mini")}
   <p class="small muted">Not tested: Team Lead, QA Tester, Finance Manager and the platform Super Admin. The README's demo accounts don't exist on production (<a href="#tri-demo">access blocker</a>), so five test users were invited into the QA Test Workspace.</p></div>
  <div class="slide"><h3>What was covered</h3>{table(["Test", "Status", "Notes"], [(a, st(b), esc(c)) for a, b, c in tested], "mini")}</div>
 </div>
 <h3 class="subhead">Permission matrix: expected vs observed</h3>
 <p class="small muted">Each cell shows the expected access (from the permission table in the code) above what the live site did. ✓ = as expected, ✕ = different. “Denied: message” means TaskFlow's own “You don't have access” page; “Denied: 404 page” means the page pretends not to exist.</p>
 {matrix}
 <p class="small muted">Correction made while reviewing: the script's expected value for Developer → Finance was based on <i>finance.view</i> only. The Finance layout also admits roles with <i>expense.submit</i> to “My expenses”, so the expected result is that page, and the defect is the error shown when it opens.</p>
 <div class="grid g2">
  <div class="slide"><h3>Role change on a live session</h3>{table(["#", "Step", "Observed"], rc_rows, "mini")}
   <p class="small">The new role took effect on the existing session without signing in again, and the old session cookie was rejected after sign-out. The Developer role was restored afterwards.</p></div>
  <div class="slide"><h3>Evidence</h3><div class="ev-grid sm">
   {tile(T + "RB-02-viewer-settings-members.jpg", "Viewer opens Members & invitations: “You don't have access”", "Viewer · members")}
   {tile(T + "RB-03-viewer-other-org.jpg", "Viewer opens another organization's URL: 404 page", "Other org")}
   {tile(T + "RB-04-client-portal.jpg", "Client is sent to the client portal", "Client portal")}
   {tile(T + "RB-02-dev-finance.jpg", "Developer opens Finance: “Unexpected error” (BUG-08)", "BUG-08")}
   {tile(T + "RB-05-role-changed-to-viewer.jpg", "Owner changes the Developer's role to Viewer", "Role change")}
   {tile(T + "RB-06-session-after-role-change.jpg", "Same session after the change: Viewer access applies", "After change")}
   {tile(T + "RB-00-demo-login-rejected.jpg", "README demo account rejected on production (access blocker)", "Demo login")}
   {tile(T + "RB-02-owner-settings-members.jpg", "Owner opens Members & invitations: allowed", "Owner · members")}</div></div>
 </div>
 <p class="small">Raw results: {ext(H.GH + "/blob/main/" + R + "rbac.json", "rbac.json")} · {ext(H.GH + "/blob/main/" + R + "rbac-role-change.json", "rbac-role-change.json")} · Downloads: <a href="assets/docs/RBAC-Test-Report.pdf" target="_blank" rel="noopener">PDF report</a> · <a href="assets/docs/rbac-matrix.xlsx" download>Excel matrix</a> · <a href="assets/docs/rbac-matrix.csv" download>CSV</a></p>
</div></section>"""

    # ------------------------------------------------------------------ 4 accessibility
    pg = [a for a in AX if "axe" in a]
    fe = next(a for a in AX if "formErrors" in a); md = next(a for a in AX if "modal" in a)
    vio = lambda a: ", ".join(f'{v["id"]} ({v["nodes"]})' for v in a["axe"]["violations"]) or "None"
    yes = lambda b: "Yes" if b else "No"
    def kb(a): k = a["keyboardSummary"]; return f'{k["withVisibleFocus"]} of {k["stopsReached"]}'
    per_app = [(f'{a["app"]}<small>{esc(a["page"])}</small>', vio(a), kb(a), a["keyboardSummary"]["unnamed"], a["headingCheck"]["h1Count"], "Yes" if a["headingCheck"]["skippedLevels"] else "No", f'{a["images"]["missingAlt"]} of {a["images"]["total"]}', a["lang"]) for a in pg]
    shots = {a["app"]: f'a11y/A11Y-{a["app"].replace(" ", "")}-focus.jpg' for a in pg}
    def appsum(fn): return "; ".join(fn(a) for a in pg)
    checks = [
     ("Keyboard navigation", "2.1.1", "Pressed Tab up to 20 times on each page and recorded every stop", "Every control can be reached in a logical order",
      "All six pages reachable by keyboard; " + appsum(lambda a: f'{a["app"]} {a["keyboardSummary"]["stopsReached"]} stops'), "A11Y-*-focus screenshots", "Keyboard-only and switch users"),
     ("Visible focus", "2.4.7", "Checked each Tab stop for a visible outline or focus style", "The focused element is always visible",
      "Visible on every stop on five pages. Yora Beauty: " + kb(next(a for a in pg if a["app"] == "Yora Beauty")) + " stops; the “Sign in” link only loses its underline (needs manual review)", "A11Y-Yora-signin-focused / unfocused", "Keyboard users lose their place"),
     ("Form labels", "1.3.1, 3.3.2", "Read the label of each field on the TaskFlow sign-in form", "Every field has a programmatic label", "Email and Password have labels", "A11Y-TaskFlow-form-errors", "Screen-reader users know what to type"),
     ("Button and link names", "4.1.2, 2.4.4", "axe <code>link-name</code>/<code>button-name</code> plus unnamed Tab stops", "Every control has an accessible name",
      "BevSupply: 2 links without a name (the wishlist icon links); others: all named", "accessibility.json", "Screen readers announce just “link”"),
     ("Image alternative text", "1.1.1", "Counted &lt;img&gt; elements without alt", "Informative images have alt text", "No image without alt on the six pages", "accessibility.json", "Blind users miss content"),
     ("Colour contrast", "1.4.3", "axe <code>color-contrast</code>", "Text contrast at least 4.5:1 (3:1 for large text)",
      "Issues on BevSupply (22 elements), Yora Beauty (3), BrandAI (1), CineVault (1); none flagged on TaskFlow sign-in and Her Solution (TaskFlow has 3 items axe could not decide)", "accessibility.json", "Low-vision users and anyone in bright light"),
     ("Heading structure", "1.3.1, 2.4.6", "Listed headings and checked for one h1 and skipped levels", "One h1, no skipped levels", "One h1 on every page; Her Solution skips a level", "accessibility.json", "Screen-reader users navigate by headings"),
     ("Form error messages", "3.3.1", "Submitted the TaskFlow sign-in form empty and read the field attributes",
      "Errors shown in text and linked to their field", f'Errors shown; fields get aria-invalid="{fe["formErrors"][0]["ariaInvalid"]}" and focus moves to Email; the error text is not linked with aria-describedby (observation)', "A11Y-TaskFlow-form-errors", "Screen readers may not read the reason"),
     ("Screen-reader labels", "2.5.3", "axe <code>label-content-name-mismatch</code>", "The accessible name contains the visible text", "CineVault 18 elements, Yora Beauty 1: the spoken name differs from the visible text", "accessibility.json", "Voice-control users cannot say what they see"),
     ("Modal keyboard behaviour", "2.1.2, 2.4.3", "Opened TaskFlow's Invite dialog with the keyboard, tabbed through it, pressed Escape",
      "Focus moves in, stays inside, Escape closes, focus returns", f'Opens by keyboard: {yes(md["modal"]["opensWithKeyboard"])}; focus moves in: {yes(md["modal"]["focusMovesIntoDialog"])}; trapped: {yes(md["modal"]["focusTrappedWhileOpen"])}; Escape closes: {yes(md["modal"]["escapeCloses"])}; focus returns: {yes(md["modal"]["focusReturnsToTrigger"])}; labelled: {yes(md["modal"]["labelled"])}; aria-modal not set', "A11Y-TaskFlow-modal", "Keyboard users get stuck or lost"),
    ]
    a11y_html = f"""
<section id="accessibility" class="band"><div class="wrap">
 {head("04 · Accessibility", "Basic accessibility <em>checks</em>", "Checked against WCAG 2.2 level AA success criteria as a reference. These are automated rules (axe-core 4.14) plus scripted keyboard checks on one page per app. They find common problems; they are <b>not</b> a full audit and do not show that any site is WCAG compliant.")}
 {table(["Check", "WCAG 2.2", "How I tested", "Expected", "Actual (15 Dec 2026)", "Evidence", "Who is affected"], [(f"<b>{a}</b>", b, c, d, esc(e) if "<" not in e else e, f, g) for a, b, c, d, e, f, g in checks])}
 <h3 class="subhead">Results per page</h3>
 {table(["App / page", "axe violations (elements)", "Visible focus", "Unnamed stops", "h1", "Skipped levels", "Images without alt", "lang"], per_app)}
 <div class="ev-grid sm">{"".join(tile(p, f"{a}: keyboard focus check", a) for a, p in shots.items())}{tile("a11y/A11Y-TaskFlow-modal.jpg", "TaskFlow Invite dialog opened by keyboard", "Modal")}{tile("a11y/A11Y-Yora-signin-focused.jpg", "Yora Beauty “Sign in” link while focused: no focus ring", "Yora focus")}</div>
 <p class="small muted">Not done: testing with a real screen reader (NVDA, VoiceOver), zoom to 400%, and pages behind sign-in. Results apply only to the pages listed. Raw results: {ext(H.GH + "/blob/main/" + R + "accessibility.json", "accessibility.json")} · <a href="assets/docs/Accessibility-Checklist.pdf" target="_blank" rel="noopener">Checklist (PDF)</a> · <a href="assets/docs/accessibility-checklist.csv" download>CSV</a></p>
</div></section>"""

    # ------------------------------------------------------------------ 5 devtools
    bs, cv, tf = DT[0], DT[1], DT[2]
    req = next(x for x in DT if "request" in x)["request"]; ck = next(x for x in DT if "cookies" in x)["cookies"][0]
    timing = [(f'{x["app"]}<small>{x["page"]}</small>', x["timing"]["ttfbMs"], x["timing"]["domContentLoadedMs"], x["timing"]["loadMs"], len(x["consoleErrors"]), len(x["failedResponses"]) + len(x["failedRequests"])) for x in (bs, cv, tf)]
    inv_dev = next(x for x in INV if x["role"] == "dev")["attempts"][0]
    panels = [("Console", "JavaScript errors and warnings", f'BevSupply: 1 error (image 404, <a href="defects.html#BUG-04">BUG-04</a>); TaskFlow Developer finance page: “Minified React error #441” (<a href="defects.html#BUG-08">BUG-08</a>)'),
              ("Network", "Every request with method, status and timing", f'BevSupply sign-in: <code>{req["method"]} /api/auth/login → {req["status"]}</code>'),
              ("Failed requests", "Requests that never got an answer", f'CineVault: {len(cv["failedRequests"])} requests to archive.org failed with ERR_TUNNEL_CONNECTION_FAILED (test network)'),
              ("Status codes", "Which layer answered and how", "500 on BevSupply sign-in; 404 on another TaskFlow organization; 200 with an error page on BUG-08"),
              ("Request & response", "Payload sent and body returned", f'Response <code>{esc(req["responseBody"])}</code>; the password is hidden in the record'),
              ("Storage", "localStorage and sessionStorage", "Empty on BevSupply, CineVault and TaskFlow sign-in pages: no tokens kept in storage"),
              ("Cookies", "Session cookie flags", f'TaskFlow <code>{ck["name"]}</code>: HttpOnly {yes(ck["httpOnly"])}, Secure {yes(ck["secure"])}, SameSite {ck["sameSite"]}, persistent {yes(not ck["session"])}'),
              ("Device emulation", "Phone and tablet sizes", "Screen-size check at 6 sizes; found BUG-05 (sideways scroll at 390 px) and BUG-04 on every size"),
              ("Performance", "Navigation timing (not a full profile)", "TTFB, DOM ready and load per page, in the table below"),
              ("Elements (DOM)", "Attributes the user cannot see", "aria-invalid and aria-describedby on TaskFlow form errors; focus styles")]
    layers = [("Frontend", "Console errors with no failed request; the page throws while rendering", "BUG-08: page document 200, React error in the console"),
              ("Backend / API", "Request reaches the server and gets 5xx", "BUG-01: POST /api/auth/login → 500"),
              ("API validation", "4xx with field details", "BevSupply API-05: invalid e-mail → 400 with field list (correct)"),
              ("Database", "Only by inference: requests that need data fail, others work", "BUG-01: suspected database cause. I had no database access, so this stays “suspected”"),
              ("Third party", "Failed requests to another domain", "BUG-04: image from images.unsplash.com → 404; CineVault posters from archive.org (blocked by my network)"),
              ("Browser-specific", "Same steps pass in one browser and fail in another", "Not determined: only Chromium was used, so no result is called browser-specific")]
    dev_html = f"""
<section id="devtools"><div class="wrap">
 {head("05 · Browser DevTools", "What DevTools <em>tells me</em>", "When something looks wrong, the browser's developer tools show which layer failed. The examples below were captured on 15 Dec 2026 with Playwright's console, network and storage events: the same data the DevTools Console, Network and Application panels show.")}
 {table(["Panel", "What I look at", "Real example"], [(f"<b>{a}</b>", b, c) for a, b, c in panels])}
 <div class="grid g2">
  <div class="slide"><h3>Example: BevSupply sign-in (BUG-01)</h3>
   <pre class="mail">{esc(req["method"])} {esc(req["url"])}
Status: {req["status"]}
Request body:  {esc(req["requestBody"])}
Response body: {esc(req["responseBody"])}</pre>
   <p class="small">The browser did its job: the request left, the server answered 500. So this is not a frontend bug; it is on the server side. Together with the API checks, it points at the database layer (suspected).</p></div>
  <div class="slide"><h3>Example: TaskFlow Developer finance page (BUG-08)</h3>
   <pre class="mail">Final URL:  {esc(inv_dev["final"])}
Documents:  {esc(", ".join(inv_dev["documents"]))}
Failed requests: {len(inv_dev["failedRequests"])}
Console: {esc(inv_dev["consoleErrors"][0][:80])}…</pre>
   <p class="small">No request failed and the page came back 200, yet the user sees an error: the page failed while it was being built for this role. Comparing roles (Owner fine, Viewer correctly denied) narrowed it to the role's permissions.</p></div>
 </div>
 <h3 class="subhead">Telling the layers apart</h3>
 {table(["Layer", "Signal in DevTools", "Example from my work"], [(f"<b>{a}</b>", b, c) for a, b, c in layers])}
 <h3 class="subhead">Page timing (one load each, desktop)</h3>
 {table(["Page", "Time to first byte (ms)", "DOM ready (ms)", "Load (ms)", "Console errors", "Failed requests / responses"], timing)}
 <p class="small muted">Single loads through the test network, so the timings are indicative only, not a performance test. Raw capture: {ext(H.GH + "/blob/main/" + R + "devtools.json", "devtools.json")}. I did not access any database or server internals.</p>
</div></section>"""

    # ------------------------------------------------------------------ 6 environment record
    env_fields = [("Application URL", "url"), ("Test date", "date"), ("Environment type", "type"), ("Browser and version", "browser"), ("Operating system", "os"),
                  ("Screen resolution", "res"), ("Device type", "device"), ("User role", "role"), ("Test account type", "account"), ("Network", "net"), ("Dependencies and limitations", "limits")]
    tfe = H.C.PROJECT_EXTRA["TaskFlow"]["env"]
    env_html = f"""
<section id="environment" class="band"><div class="wrap">
 {head("06 · Test environment record", "Where and how <em>it was tested</em>", "Every project report starts with the same environment record, so a developer can repeat the test. Passwords and tokens are never written down; only the kind of account is.")}
 <div class="grid g2"><div class="slide"><h3>Example: TaskFlow role session</h3>{table(["Field", "Value"], [(a, esc(tfe[k])) for a, k in env_fields], "mini")}</div>
 <div class="slide"><h3>Why each field matters</h3><ul class="tight"><li><b>URL and date:</b> production changes; a result is only true for that deploy on that day</li><li><b>Browser, OS, resolution:</b> layout and script bugs often depend on them</li><li><b>Role and account type:</b> the same page behaves differently per role (BUG-08)</li><li><b>Network:</b> a blocked host can look like an app bug (CineVault posters)</li><li><b>Limitations:</b> what was not tested is as important as what was</li></ul>
 <p><a class="btn sm" href="assets/docs/QA-Templates.pdf" target="_blank" rel="noopener">Blank environment record (template)</a></p></div></div>
</div></section>"""

    toc = [("exploratory", "Exploratory testing"), ("triage", "Bug investigation & triage"), ("rbac", "Role-based access"), ("accessibility", "Accessibility"), ("devtools", "DevTools"), ("environment", "Environment record")]
    body = page_head("QA in practice", "Testing in practice", "How I explore an application, investigate a problem, check roles and permissions, test basic accessibility and use DevTools, shown with real sessions from 15 Dec 2026. Expected and observed behaviour are kept apart, and samples are labelled.") + f"""
<section class="toc-band"><div class="wrap"><nav class="toc" aria-label="On this page">{"".join(f'<a href="#{a}">{b}</a>' for a, b in toc)}</nav></div></section>
{exp_html}{tri_html}{rbac_html}{a11y_html}{dev_html}{env_html}"""
    page("qa-practice.html", "QA in practice: exploratory, triage, roles, accessibility, DevTools — Riham Awol",
         "Real exploratory session, bug triage, role-based access matrix, basic accessibility checks and DevTools investigation on live web apps.", body, "qa-practice.html")

    # ------------------------------------------------------------------ services
    SERV = [("Website functional testing", "Forms, links, navigation, sign-in, search and the main user journeys.", "test-cases.html"),
            ("SaaS application testing", "Multi-user workflows, settings, billing screens and data that must stay per account.", "projects/taskflow.html"),
            ("Exploratory testing", "Charter-based sessions that find what scripted tests miss, with session notes.", "qa-practice.html#exploratory"),
            ("Responsive testing", "Phones, tablets and desktops: layout, overflow, touch targets and menus.", "projects/bevsupply.html"),
            ("API testing", "Status codes, validation, authentication and error responses, with a Postman collection.", "api-testing.html"),
            ("Bug investigation & reporting", "Reproduce, isolate the layer, classify, and write a report a developer can act on.", "qa-practice.html#triage"),
            ("Regression testing", "Re-check what worked before after each release or fix, using a checklist.", "docs/Regression-Checklist.html"),
            ("Basic accessibility testing", "Keyboard, focus, labels, contrast and headings against WCAG 2.2 AA (not a certified audit).", "qa-practice.html#accessibility"),
            ("Playwright automation", "Automated checks for the flows that must never break, with reports and traces.", "playwright.html")]
    # per service: what I test, what the client provides, deliverables, included, excluded, manual or automated, sample deliverable
    SD = {
     "Website functional testing": ("Forms, links, navigation, sign-in, search and the main user journeys on the pages we agree.",
        "The site URL (staging if possible), test accounts, and the pages or features that matter most.",
        "Test cases (spreadsheet), bug reports with screenshots, a short summary report.",
        "Positive, negative and boundary checks; one desktop browser and one phone size unless more are agreed.",
        "Load or performance testing, security penetration testing, real payments.", "Manual", ("Sample test cases", "test-cases.html")),
     "SaaS application testing": ("Multi-user workflows, settings, billing screens in test mode, roles, and data that must stay inside each account.",
        "A test environment, one test account per role, and the billing test mode if billing is in scope.",
        "Test cases, a role and permission matrix, bug reports, a summary report.",
        "Role and permission checks; checks that one account cannot see another account's data.",
        "Real card payments, changes to production data without your approval, compliance certification.", "Manual", ("Role permission matrix", "qa-practice.html#rbac")),
     "Exploratory testing": ("The riskiest area of the app, in time-boxed sessions with a written charter.",
        "Access to the app and a short note on what worries you most.",
        "A session report (charter, notes, issues, questions) and bug reports.",
        "The number and length of sessions agreed before we start.",
        "Full regression coverage and a complete scripted test-case suite.", "Manual", ("Exploratory session report", "docs/Exploratory-Session-Report.html")),
     "Responsive testing": ("Layouts at phone, tablet and desktop widths: overflow, menus, touch targets, text and images.",
        "The URL, the pages to check, and the devices or browsers your users have.",
        "A screen-size matrix with screenshots and bug reports.",
        "Emulated sizes from 320 px to 1920 px in Chromium; other browsers as agreed.",
        "Testing on physical devices I do not have (emulated sizes are used and labelled as such).", "Manual, with scripted screenshots", ("BevSupply screen-size results", "projects/bevsupply.html")),
     "API testing": ("Status codes, response bodies, validation, authentication and error responses for the endpoints we agree.",
        "API documentation or a list of endpoints, a test base URL, and test credentials shared securely (never in files).",
        "A Postman collection with assertions, an environment template with placeholders, an API test report, bug reports.",
        "GET, POST, PUT, PATCH and DELETE requests, negative cases and authorization checks.",
        "Load testing and security penetration testing.", "Manual and automated (Postman / Newman)", ("API test report", "docs/API-Test-Report.html")),
     "Bug investigation & reporting": ("Issues you already see: I reproduce them and isolate the layer (UI, API, data or environment).",
        "A description of the issue, access to the app, and logs if you have them.",
        "Reproducible bug reports with steps, evidence, severity, priority and investigation notes.",
        "Reproduction and isolation with DevTools and direct API requests.",
        "Fixing the code. A cause is labelled suspected unless a log or the code confirms it.", "Manual", ("Sample bug report (PDF)", H.SAMPLE_BUG)),
     "Regression testing": ("Features that worked before, re-checked after a release or a fix.",
        "Release notes or a list of changes, and existing test cases if you have them.",
        "A regression checklist, execution results and bug reports.",
        "Re-running the agreed checklist and retesting fixed bugs.",
        "Testing new features that are not in the agreed scope.", "Manual (automated where a suite already exists)", ("Regression checklist", "docs/Regression-Checklist.html")),
     "Basic accessibility testing": ("Keyboard navigation, visible focus, labels, contrast and headings, plus automated axe rules.",
        "The URL and the pages to check.",
        "An accessibility checklist with results and a list of issues.",
        "Checks against selected WCAG 2.2 AA criteria.",
        "A certified audit or a compliance statement, and full screen-reader testing.", "Manual and automated rules (axe)", ("Accessibility checklist", "docs/Accessibility-Checklist.html")),
     "Playwright automation": ("The critical journeys that must never break, in the browser and through the API.",
        "Repository access (or a separate repository), a test environment, and test accounts provided as CI secrets.",
        "A Playwright project (page objects, fixtures), HTML reports and traces, a GitHub Actions workflow, a README.",
        "The critical flows we agree on.",
        "Automating every test, and maintenance after handover unless agreed.", "Automated", ("Playwright framework", "playwright.html")),
    }
    assert [t for t, _, _ in SERV] == list(SD), "service details out of sync"
    def svc_card(i, t, d):
        w, cp, dl, inc, exc, mode, (sn, sh) = SD[t]
        return (f'<article class="slide svc-card" id="svc-{i}"><div class="slide-top"><span class="num">{i:02d}</span><span class="label block">{mode.split(" (")[0].split(",")[0]}</span></div><h3>{t}</h3><p class="muted">{d}</p>'
                f'<dl class="svc-dl"><dt>What I will test</dt><dd>{w}</dd><dt>What you provide</dt><dd>{cp}</dd><dt>Deliverables</dt><dd>{dl}</dd>'
                f'<dt>Included</dt><dd>{inc}</dd><dt>Not included</dt><dd>{exc}</dd><dt>Manual or automated</dt><dd>{mode}</dd></dl>'
                f'<p class="small svc-sample">Sample deliverable: <a href="{sh}"{" download" if sh.endswith(".pdf") else ""}>{sn} →</a></p></article>')
    PKG = [("Quick test", "For a small site or one new feature", ["Smoke test of the main user journeys", "Functional checks of agreed pages or features", "One desktop browser and one phone size", "Bug reports with steps, screenshots and severity", "Short summary of what works and what doesn't"]),
           ("Standard QA", "For a web app before a release", ["Everything in Quick test", "Test cases for the agreed features (positive, negative, boundary)", "Exploratory session on the riskiest area", "Responsive check on phone, tablet and desktop", "Basic accessibility checks", "Bug reports with severity and priority", "One round of retesting after fixes", "Test summary report"]),
           ("Comprehensive QA", "For a SaaS product or a larger release", ["Everything in Standard QA", "Test plan and requirements traceability", "Role and permission testing", "API checks with a Postman collection", "Extra browsers as agreed (Firefox, WebKit)", "Regression checklist", "Playwright automation of agreed critical flows", "Retesting and a final execution report"])]
    STEPS = [("Discussion", "We talk about the app, the users, the deadline and what worries you most. I ask questions until the scope is clear."),
             ("Access and setup", "You share a test environment (staging if possible), test accounts per role and any test data. I confirm everything works before the clock starts."),
             ("Scope and planning", "I send a short plan: what will be tested, what won't, on which browsers and devices, and when you get each report."),
             ("Test execution", "I test as agreed and send short progress updates. Blockers (no access, environment down) are raised the same day, not at the end."),
             ("Reporting", "Bug reports with steps, expected and actual results, severity, priority and evidence, plus a summary in plain language."),
             ("Retesting", "When fixes are ready I retest them and check the areas around them for regressions."),
             ("Final delivery", "A final report and all files (spreadsheets, PDFs, scripts if any). Open issues are listed, nothing is left vague.")]
    CATS = [
     ("manual", "Manual QA testing", "For websites, web apps and SaaS products before a release or after a change.",
      ["Main user journeys: sign-up, sign-in, forms, search, checkout or booking", "Positive, negative and boundary cases (BVA, equivalence partitioning)", "Exploratory sessions on the riskiest areas",
       "Roles and permissions", "Responsive layouts on phone, tablet and desktop", "Basic accessibility (keyboard, focus, labels, contrast)", "Regression after fixes"],
      ["Test cases you can reuse (spreadsheet)", "Bug reports with steps, expected vs actual, severity, priority and screenshots", "A plain-language summary of what works, what doesn't and what was not tested"],
      ["Test plan (scope, browsers, devices)", "Test cases or checklist", "Bug reports", "Execution summary", "Retest report"],
      [("Test cases", "test-cases.html"), ("Bug reports", "defects.html"), ("Exploratory session", "qa-practice.html#exploratory")]),
     ("api", "API testing", "For REST APIs behind a web or mobile app.",
      ["Every method you use: GET, POST, PUT, PATCH, DELETE", "Status codes and response bodies", "Authentication and authorization (one user reading another's data)",
       "Invalid input, missing fields and error messages", "Idempotency, duplicates and retries where money or orders are involved", "Response times on normal requests"],
      ["A Postman collection with assertions that your team can keep running", "An environment file with placeholders, never real secrets", "Defect reports with the exact request and response"],
      ["Postman collection + environment template", "API test report", "Defect reports", "Optional SQL checks on the data behind the API"],
      [("API testing", "api-testing.html"), ("Payment API case study", "fintech-qa.html"), ("SQL checks", "sql-testing.html")]),
     ("automation", "Playwright automation testing", "For flows that must not break between releases.",
      ["Critical user journeys in the browser", "API tests in the same suite", "Checks that run in CI on every change"],
      ["A Playwright project in your repository: page objects, fixtures, test data", "HTML reports, screenshots and traces on failure", "A GitHub Actions workflow", "A short README: how to install, run and extend it"],
      ["Agreed automated tests", "CI workflow", "Run report", "Handover notes"],
      [("Playwright framework", "playwright.html"), ("Live-site scripts", "automation.html")]),
    ]
    COMM = ["Short written updates at the end of each testing day", "Blockers (no access, environment down) raised the same day", "Questions asked early, in English, by e-mail or your team's chat",
            "Reports in the format your team uses (Jira-style fields by default)"]
    serv_html = page_head("QA services", "QA testing services", "Manual, SaaS, API and exploratory testing for web applications, with Playwright automation where checks repeat. Based in Ethiopia (UTC+3), available for international remote work.",
                          f'<div class="btns"><a class="btn wine" href="contact.html#hire">Hire Me for QA Testing</a><a class="btn" href="{H.esc(H.MAILTO)}">E-mail a project inquiry</a><a class="btn" href="{H.SAMPLE_BUG}" download>Sample bug report (PDF)</a></div>') + f"""
<section class="toc-band"><div class="wrap"><nav class="toc" aria-label="On this page">{"".join(f'<a href="#{k}">{t}</a>' for k, t, *_ in CATS)}<a href="#more-services">All 9 services</a><a href="#packages">Packages</a><a href="#process">Process</a><a href="#inquiry">Inquiry</a></nav></div></section>
{"".join(f"""<section id="{k}"{' class="band"' if i % 2 else ''}><div class="wrap">
 {head(f"Service {i + 1}", t, d)}
 <div class="grid g3 svc">
  <div class="slide"><h3>What I test</h3><ul class="check">{"".join(f"<li>{x}</li>" for x in what)}</ul></div>
  <div class="slide"><h3>What you receive</h3><ul class="check">{"".join(f"<li>{x}</li>" for x in recv)}</ul><h3>Deliverables</h3><ul class="chips">{"".join(f"<li>{x}</li>" for x in dl)}</ul></div>
  <div class="slide"><h3>Process</h3><ol class="tight"><li>Agree scope, access and test data</li><li>Plan: what will and won't be tested</li><li>Test and report as I go</li><li>Retest fixes</li><li>Final report and handover</li></ol>
   <h3>Communication</h3><ul class="tight">{"".join(f"<li>{x}</li>" for x in COMM[:2])}</ul>
   <p class="small"><b>Examples:</b> {" · ".join(f'<a href="{h}">{n}</a>' for n, h in ex)}</p></div>
 </div>
 <div class="btns"><a class="btn primary" href="contact.html?service={k}">Ask about {t.lower()}</a></div>
</div></section>""" for i, (k, t, d, what, recv, dl, ex) in enumerate(CATS))}
<section id="more-services"><div class="wrap">
 {head("All services", "Nine <em>services</em>", "What each one covers, what I need from you, what you receive and what is not included. Each links to a sample deliverable from my own work on this site.")}
 <div class="grid g3 svc-cards">{"".join(svc_card(i, t, d) for i, (t, d, h) in enumerate(SERV, 1))}</div>
</div></section>
<section class="band" id="packages"><div class="wrap">
 {head("Packages", "Ways to <em>work together</em>", "Starting points, not fixed offers. Every package is customised to your app and agreed before work starts. Price and timeline are on request, based on the scope.")}
 <div class="grid g3 pkgs">{"".join(f'<article class="slide pkg"><span class="kind">Customisable · on request</span><h3 class="deck-h">{t}</h3><p class="muted">{d}</p><ul>{"".join(f"<li>{x}</li>" for x in xs)}</ul><a class="btn sm primary" href="contact.html?package={H._q(t)}#contact-form">Ask about {t}</a></article>' for t, d, xs in PKG)}</div>
 <p class="pkg-note">All packages can be customized based on application size, testing scope, complexity and deadlines. Contact me to discuss your requirements and receive a project-specific quotation.</p>
 <p class="small muted">Coverage is always limited by time and access. Each report says exactly what was and was not tested, so “tested” never means more than it should.</p>
 <div class="btns"><a class="btn wine" href="contact.html#hire">Hire Me for QA Testing</a></div>
</div></section>
<section id="process"><div class="wrap">
 {head("How it works", "From first message to <em>final report</em>")}
 <ol class="process">{"".join(f'<li><span class="pn">{i}</span><div><b>{t}</b><p>{d}</p></div></li>' for i, (t, d) in enumerate(STEPS, 1))}</ol>
 <div class="grid g2" style="margin-top:24px">
  <div class="slide"><h3>What you can expect from me</h3><ul><li><b>Communication:</b> clear, short updates in English, and questions asked early</li><li><b>Reliability:</b> I test what we agreed and say plainly what I could not test</li><li><b>Deadlines:</b> I agree dates I can keep, and warn you early if anything puts them at risk</li><li><b>Follow-through:</b> I retest fixes and close the loop on every bug I report</li></ul>
  <p class="small muted">No guaranteed bug counts or “100% coverage”: testing reduces risk within the agreed scope and time.</p></div>
  <div class="slide" id="inquiry"><h3>Inquiry</h3><p>Send the app link, what you want tested, the deadline and any test accounts you can share. I reply with questions or a short plan, and a quote based on the scope.</p>
   <h3>Availability</h3><ul>{"".join(f"<li>{x}</li>" for x in H.AVAIL)}</ul>
   <p class="small">{H.esc(H.TIMELINE_NOTE)}</p>
   <p class="small muted">{H.esc(H.STATEMENT)} The applications tested on this site are my own; no client work or client feedback is shown.</p>
   <div class="btns"><a class="btn wine" href="contact.html#hire">Hire Me for QA Testing</a><a class="btn" href="{H.esc(H.MAILTO)}">E-mail me</a></div></div>
 </div>
</div></section>"""
    page("services.html", "QA testing services — Junior QA Engineer Riham Awol", "QA services for web apps and SaaS: manual, SaaS, API, exploratory, responsive and regression testing, plus Playwright automation. What is included, what you provide and what you receive.", serv_html, "services.html")

    return dict(rbac=RB, matched=matched, ax=AX, xp=XP, inv=INV, rc=RC, dt=DT, cls=CLS, tri=TRI)


# ---------------------------------------------------------------------- downloadable reports
def docs(H, root, ctx, shell, write):
    esc = H.esc
    from docs_gen import table, ul
    RB, AX, XP, INV, RC = ctx["rbac"], ctx["ax"], ctx["xp"], ctx["inv"], ctx["rc"]
    B = {b["id"]: b for b in H.BUGS}
    fu = "Follow-up session, 15 Dec 2026 (scripts 10–14)"
    tmpl = '<p class="banner">TEMPLATE: blank forms to copy. Nothing in this document is a test result.</p>'

    # bug report (real, full format)
    def bug_doc(b):
        rows = [("Bug ID", b["id"]), ("Title", b["title"]), ("Project / module", f'{b["project"]} · {b["module"]}'), ("Environment", b["env"]), ("Browser / device", b["device"]),
                ("Found in", b["found"]), ("Preconditions", b["pre"]), ("Severity", f'{b["severity"]}: {esc(b["why"])}'), ("Priority", b["priority"]), ("User impact", esc(b["impact"])),
                ("Frequency / reproducibility", esc(b["repro"])), ("Status", f'{b["status"]}: {b["status_note"]}'), ("Retest status", b["retest"])]
        return (f"<h2>{b['id']} · {b['title']}</h2>" + table(["Field", "Value"], rows) + "<h3>Steps to reproduce</h3><ol>" + "".join(f"<li>{s}</li>" for s in b["steps"]) + "</ol>"
                + table(["Expected", "Actual"], [(esc(b["expected"]), esc(b["actual"]))]) + f"<h3>Investigation</h3><p>{b['notes']}</p><h3>{esc(b['cause_label'])} cause</h3><p>{esc(b['cause'])}</p>"
                + f"<h3>Suggested resolution</h3><p>{esc(b['fix'])}</p><h3>Evidence</h3>" + "".join(f'<figure><img src="../assets/evidence/{p}" alt="{esc(c)}"><figcaption>{esc(c)}</figcaption></figure>' for p, c in b["shots"]))
    write("docs/Bug-Report.html", shell("Bug Report (real defects BUG-08 and BUG-01)", "Bug-Report",
          "<p>Two real defect reports in the full format used on this site. BUG-08 was found in the role-based access session; BUG-01 in the main cycle. Neither has a fix deployed yet.</p>" + bug_doc(B["BUG-08"]) + bug_doc(B["BUG-01"]),
          cycle="15 Dec 2026: main cycle (BUG-01) and follow-up session (BUG-08)"))

    # exploratory report
    b9 = B["BUG-09"]
    ex = (table(["Item", "Value"], [("Application", "TaskFlow (production)"), ("Environment", esc(XP["env"])), ("Date", XP["date"]), ("Charter", esc(XP["charter"])), ("Tester", "Riham Awol")])
          + "<h2>Session notes</h2>" + table(["ID", "Area", "Action", "Observed"], [(n["id"], esc(n["area"]), esc(n["action"]), esc(n["observed"])) for n in XP["notes"]])
          + "<h2>Issues</h2>" + table(["Item", "Classification", "Summary"], [("BUG-09", "Confirmed defect (Minor, P2)", esc(b9["title"])), ("X-03", "Same cause as BUG-09", "302-character name gives “Required”"),
                                                                              ("X-06", "Observation", "Typed name lost on refresh, no warning"), ("X-07", "Needs further investigation", "“Network error” after session loss"),
                                                                              ("X-08", "Needs further investigation", "Second tab gets no message when the duplicate is refused")])
          + f"<h2>BUG-09: steps, expected, actual</h2><ol>" + "".join(f"<li>{s}</li>" for s in b9["steps"]) + f"</ol><p><b>Expected:</b> {esc(b9['expected'])}</p><p><b>Actual:</b> {esc(b9['actual'])}</p><p><b>Impact:</b> {esc(b9['impact'])}</p>"
          + "<h2>Evidence</h2>" + "".join(f'<figure><img src="../assets/evidence/taskflow/{f}" alt="{c}"><figcaption>{c}</figcaption></figure>' for f, c in [("X-03-151-chars.jpg", "X-03-151: 151 characters rejected with “Required”"), ("X-07-session-lost.jpg", "X-07: sign-in page with “Network error” after session loss")])
          + "<h2>Recommendations</h2>" + ul(["Show the real length limit and add maxlength (BUG-09)", "Tell the user the session ended and keep the form (X-07)", "Show a message when a duplicate is refused (X-08)", "Warn before leaving a form with unsaved text (X-06)"]))
    write("docs/Exploratory-Session-Report.html", shell("Exploratory Session Report: TaskFlow", "Exploratory-Session-Report", ex, cycle=fu))

    # RBAC report
    roles = list(dict.fromkeys(r["role"] for r in RB)); pages = list(dict.fromkeys(r["page"] for r in RB))
    by = {(r["role"], r["page"]): r for r in RB}
    rb = ("<p>Expected access was taken from TaskFlow's permission table (<code>src/lib/permissions.js</code>) and README before testing. Observed access was checked on production with invited test users. "
          f"{ctx['matched']} of {len(RB)} checks matched; the difference is BUG-08.</p>"
          + table(["Page / action"] + [ROLE_NAME[r] for r in roles], [[esc(p)] + [(f"Exp: {esc(by[(r, p)]['expected'])}<br>Obs: {'✓' if by[(r, p)]['match'] else '✕'} {esc(by[(r, p)]['observed'])}" if (r, p) in by else "—") for r in roles] for p in pages])
          + "<h2>Role change and sessions</h2>" + table(["Step", "Observed"], [(esc(x["check"]), esc(x["observed"])) for x in RC])
          + "<h2>BUG-08 isolation</h2>" + table(["Role", "Page", "Attempts", "Outcome"], [(ROLE_NAME[x["role"]], esc(x["check"]), len(x["attempts"]), esc(x["attempts"][0]["outcome"])) for x in INV])
          + "<h2>Not covered</h2>" + ul(["Team Lead, QA Tester, Finance Manager and Super Admin roles", "Edit and delete actions per role", "Server-side API calls made directly with another role's session"]))
    write("docs/RBAC-Test-Report.html", shell("Role-Based Access Test Report: TaskFlow", "RBAC-Test-Report", rb, cycle=fu))

    # accessibility checklist (real results + blank checklist)
    pg = [a for a in AX if "axe" in a]
    ac = ("<p>Automated rules (axe-core 4.14, WCAG 2.0/2.1/2.2 A and AA tags) and scripted keyboard checks, one page per app, Chromium 158 desktop 1366×900. "
          "<b>This is not a WCAG audit and does not claim conformance.</b> Real screen readers, zoom and signed-in pages were not tested.</p>"
          + table(["App / page", "axe violations", "Visible focus", "Unnamed stops", "Skipped headings", "Images without alt"],
                  [(f'{a["app"]} · {esc(a["page"])}', ", ".join(f'{v["id"]} ({v["nodes"]})' for v in a["axe"]["violations"]) or "None",
                    f'{a["keyboardSummary"]["withVisibleFocus"]}/{a["keyboardSummary"]["stopsReached"]}', a["keyboardSummary"]["unnamed"], "Yes" if a["headingCheck"]["skippedLevels"] else "No", a["images"]["missingAlt"]) for a in pg])
          + "<h2>Reusable checklist</h2>" + table(["", "Check", "WCAG 2.2", "Result", "Notes"], [("☐", c, w, "", "") for c, w in A11Y_CHECKS]))
    write("docs/Accessibility-Checklist.html", shell("Accessibility Checklist and Results", "Accessibility-Checklist", ac, cycle=fu))

    # templates
    tp = (tmpl + "<h2>1. Bug report</h2>" + table(["Field", "Value"], [(f, "") for f in BUG_FIELDS])
          + "<h2>2. Test case</h2>" + table(["Field", "Value"], [(f, "") for f in TC_FIELDS])
          + "<h2>3. Exploratory session sheet</h2>" + table(["Field", "Value"], [(f, "") for f in ["Charter", "Application / build", "Environment", "Tester", "Date and time box"]])
          + table(["Time", "Area", "What I did", "What I saw", "Outcome"], [("", "", "", "", "")] * 6)
          + "<h2>4. Test environment record</h2>" + table(["Field", "Value"], [(f, "") for f in ENV_FIELDS]))
    write("docs/QA-Templates.html", shell("QA Templates", "QA-Templates", tp, cycle="Blank templates (not tied to a test cycle)"))

    # CSV / XLSX
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    def save(name, cols, rows, xlsx=False, about=""):
        with open(os.path.join(root, f"assets/docs/{name}.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(cols); w.writerows(rows)
        if xlsx:
            wb = Workbook(); ws = wb.active; ws.title = name[:30]; ws.append(cols)
            for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="232F4B")
            for r in rows: ws.append(list(r))
            for i in range(1, len(cols) + 1): ws.column_dimensions[ws.cell(1, i).column_letter].width = 24
            for row in ws.iter_rows():
                for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.freeze_panes = "A2"
            wb.create_sheet("About").append([about])
            wb.save(os.path.join(root, f"assets/docs/{name}.xlsx"))
    save("rbac-matrix", ["Role", "Page / action", "Path", "Permission checked", "Expected", "Observed", "As expected"],
         [(r["role_name"], r["page"], r["path"], r["permission"], r["expected"], r["observed"], "Yes" if r["match"] else "No") for r in RB], True,
         "TaskFlow role-based access, production, 15 Dec 2026 (qa-runs/2026-12-15/results/rbac.json). Expected values from src/lib/permissions.js.")
    save("accessibility-checklist", ["Check", "WCAG 2.2"] + [a["app"] for a in pg],
         [(c, w, *["" for _ in pg]) for c, w in A11Y_CHECKS] + [("axe violations (15 Dec 2026)", "", *[", ".join(f'{v["id"]} ({v["nodes"]})' for v in a["axe"]["violations"]) or "None" for a in pg])])
    save("exploratory-session-taskflow", ["ID", "Area", "Action", "Observed", "Evidence"], [(n["id"], n["area"], n["action"], n["observed"], n["shot"] or "") for n in XP["notes"]])
    wb = Workbook(); first = True
    for title, fields in [("Test cases", TC_FIELDS), ("Bug reports", BUG_FIELDS), ("Environment", ENV_FIELDS)]:
        ws = wb.active if first else wb.create_sheet(); first = False; ws.title = title; ws.append(fields)
        for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="232F4B"); c.alignment = Alignment(wrap_text=True, vertical="top")
        for i in range(1, len(fields) + 1): ws.column_dimensions[ws.cell(1, i).column_letter].width = 20
        ws.freeze_panes = "A2"
    wb.create_sheet("About").append(["TEMPLATE: blank sheets to copy. No test results."])
    wb.save(os.path.join(root, "assets/docs/qa-templates.xlsx"))

A11Y_CHECKS = [("All controls reachable with Tab in a logical order", "2.1.1, 2.4.3"), ("Focus is always visible", "2.4.7"), ("No keyboard trap (except modals that release on Escape)", "2.1.2"),
               ("Every form field has a label", "1.3.1, 3.3.2"), ("Buttons and links have accessible names", "4.1.2, 2.4.4"), ("Accessible name contains the visible text", "2.5.3"),
               ("Informative images have alt text", "1.1.1"), ("Text contrast 4.5:1 (large text 3:1)", "1.4.3"), ("One h1, no skipped heading levels", "1.3.1, 2.4.6"),
               ("Form errors described in text and linked to the field", "3.3.1"), ("Dialogs: focus moves in, is contained, Escape closes, focus returns", "2.1.2, 2.4.3"),
               ("Page language set", "3.1.1"), ("Touch targets at least 24×24 px", "2.5.8"), ("Content reflows at 320 px without sideways scrolling", "1.4.10")]
BUG_FIELDS = ["Bug ID", "Title", "Project / module", "Environment", "Browser / device", "Preconditions", "Steps to reproduce", "Expected result", "Actual result", "Severity",
              "Priority", "User impact", "Frequency / reproducibility", "Screenshots / evidence", "Suggested resolution", "Status", "Retest status"]
TC_FIELDS = ["Test case ID", "Requirement", "Module", "Scenario", "Preconditions", "Test steps", "Test data", "Expected result", "Actual result", "Status", "Priority", "Executed by / date", "Related bug", "Evidence"]
ENV_FIELDS = ["Application URL", "Test date", "Environment type", "Browser and version", "Operating system", "Screen resolution", "Device type", "User role", "Test account type (no passwords)", "Network", "Dependencies and limitations"]
