"""The six formal QA documents, as print-ready HTML (docs/*.html). make_pdfs.js turns them into PDFs."""
import html
import qa_data as D
import qa_meta as M
import content as C

def esc(s): return html.escape(str(s), quote=True)
def table(head, rows):
    return "<table><thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" + "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"
def ul(xs): return "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"

def shell(title, docid, body, cycle="Live production test cycle, 15 Dec 2026: TaskFlow, BevSupply, BrandAI, CineVault, Her Solution", banner=""):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — Riham Awol</title><link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml"><link rel="icon" href="../assets/img/favicon-32.png" sizes="32x32" type="image/png"><link rel="stylesheet" href="../assets/css/doc.css"></head><body>
<nav class="docnav"><a href="../docs.html">← QA documents</a><a href="../assets/docs/{docid}.pdf" target="_blank" rel="noopener">Download PDF</a></nav>
<main class="doc">
<header class="dochead"><p class="brand">RIHAM AWOL · QA</p><h1>{esc(title)}</h1>
<table class="meta"><tr><th>Document ID</th><td>{docid}</td><th>Version</th><td>1.0</td></tr>
<tr><th>Author</th><td>Riham Awol (QA Engineer)</td><th>Date</th><td>15 December 2026</td></tr>
<tr><th>Cycle</th><td colspan="3">{cycle}</td></tr></table>{banner}</header>
{body}
</main></body></html>"""

def build(ROOT, TCS, BUGS, API, RTM, PM, write):
    import os
    SHOTS = sum(len([f for f in fs if f.endswith((".jpg", ".png"))]) for d, _, fs in os.walk(os.path.join(ROOT, "assets/evidence")) if "paysure" not in d)  # PaySure covers are from a local run, not this cycle
    N = len(TCS); P = sum(t["status"] == "Passed" for t in TCS); F = N - P
    AP = sum(a["status"] == "Passed" for a in API)
    apps = D.APPS
    per = [(a, sum(t["project"] == a for t in TCS), sum(t["project"] == a and t["status"] == "Passed" for t in TCS)) for a in apps]

    # ---------------------------------------------------------------- 1 test plan
    plan = f"""
<h2>1. Document information</h2><p>Test plan for a one-day test cycle on five live web applications built by the author. Status: executed. Results are in the Test Execution Report (Test-Execution-Report).</p>
<h2>2. Project overview</h2>{table(["Application", "Type", "URL"], [(p['name'], esc(p['kind']), esc(p['live'] or '—')) for p in C.PROJECTS if p['name'] in apps])}
<h2>3. Testing objectives</h2>{ul(["Confirm the core user flows work on production", "Find defects in money, authentication and access control first", "Check behaviour at input boundaries", "Check layouts from 320 px to 1920 px", "Produce reproducible defect reports with evidence"])}
<h2>4. Scope of testing</h2>{ul([esc(p['name'] + ': ' + p['scope']) for p in C.PROJECTS if p['name'] in apps])}
<h2>5. Out of scope</h2>{ul([esc(p['name'] + ': ' + p['out']) for p in C.PROJECTS if p['name'] in apps] + ["Firefox, Safari/WebKit and real mobile devices (gap; see risks)", "Load and performance testing"])}
<h2>6. Testing strategy</h2><p>Risk-based: money, sign-in and data isolation are tested first and most deeply. Test cases are written before execution from requirements derived from each application's UI and README. Cases are executed with Playwright scripts that take a screenshot at each check; each result is reviewed by hand. API requests are used to isolate the failing layer. CI logs are reviewed for the automated suites.</p>
<h2>7. Testing types</h2>{ul(["Smoke", "Functional (positive)", "Negative", "Boundary value analysis and equivalence partitioning", "Validation", "Security-oriented functional checks (access control, session, HTML injection)", "Responsive / compatibility (Chromium, 6 sizes)", "API (status codes, validation, auth)", "CI pipeline review"])}
<h2>8. Test environment</h2>{table(["Item", "Value"], [("Environment", "Production sites (no staging available)"), ("Browser", "Chromium 158 via Playwright 1.63, headless"), ("Devices", "Desktop 1366×768/900, 1920×1080; tablet 768×1024; Pixel 7 and iPhone 13 emulated; 320×640"), ("API client", "Python 3 urllib")])}
<h2>9. Hardware and software requirements</h2>{ul(["Linux machine with Node.js 22 and Python 3", "Playwright with Chromium", "Network access to the application hosts", "GitHub account to read CI logs"])}
<h2>10. Test data</h2>{ul(["One TaskFlow test account and workspace \"QA Test Workspace\" with an example.com address", "Unregistered addresses for negative login tests (qa.nobody@example.com)", "BevSupply product Classic Cola 330ml Can (tiers 6+/48+/240+); codes FAKECODE and BEV10", "Her Solution demo PIN 1234 (from the project README)", "Credentials supplied through environment variables, never stored in scripts"])}
<h2>11. Entry criteria</h2>{ul(["Applications reachable", "Test cases written and reviewed", "Test account available"])}
<h2>12. Exit criteria</h2>{ul(["All planned cases executed", "Every failure reported with evidence", "Critical and major defects communicated", "Execution report written"])}
<h2>13. Test deliverables</h2>{ul(["Test plan (this document)", "Test cases and RTM", "Defect reports", "Test execution report", "API test report", "Automation report", "Scripts and raw JSON results (qa-runs/2026-12-15)"])}
<h2>14. Roles and responsibilities</h2>{table(["Role", "Who", "Responsibility"], [("QA engineer", "Riham Awol", "Plan, design, execute, report, retest"), ("Developer", "Riham Awol (own projects)", "Fix defects"), ("Approver", "Hiring reviewer / project owner", "Review the report")])}
<h2>15. Risk assessment</h2>{table(["Risk", "Likelihood", "Impact"], [("Testing on production creates real data", "High", "Medium"), ("Safety features alert real responders (Her Solution)", "High", "High"), ("Only Chromium tested", "Certain", "Medium"), ("No formal requirements", "Certain", "Medium"), ("Free hosting sleeps (slow first request)", "Medium", "Low")])}
<h2>16. Risk mitigation</h2>{ul(["Single, clearly named test account; leftover data listed in the report", "Her Solution tested read-only: no report, SOS or alarm", "Browser gap stated in every report; next step is Firefox/WebKit", "Requirements written down and labelled as derived", "Long timeouts and a warm-up request"])}
<h2>17. Defect management</h2><p>Severity (user impact): Critical, Major, Medium, Minor. Priority (fix order) is set separately. Priority: P0 Immediate, P1 High, P2 Medium, P3 Low. Lifecycle: New → Assigned → In Progress → Fixed → Retest → Verified → Closed (side states Reopened, Rejected, Duplicate, Deferred). Each report has steps, expected vs actual, environment, reproducibility, evidence and related cases. A cause is labelled suspected unless a log or code confirms it.</p>
<h2>18. Test execution process</h2>{ul(["Smoke test each app", "Run functional, negative and boundary cases per module", "Run screen-size matrix and API checks", "Review every result and screenshot", "Report failures as defects; investigate the layer", "Write the execution report"])}
<h2>19. Test completion criteria</h2><p>All {N} UI cases, {len(API)} API checks and the screen-size matrix executed; {sum(b['cycle'] == 'main' for b in BUGS)} defects reported. Met on 15 Dec 2026.</p>
<h2>20. Approval and sign-off</h2>{table(["Role", "Name", "Date", "Signature"], [("Prepared by", "Riham Awol", "15 Dec 2026", ""), ("Reviewed by", "", "", ""), ("Approved by", "", "", "")])}"""
    write("docs/Test-Plan.html", shell("Test Plan", "Test-Plan", plan))

    # ---------------------------------------------------------------- 2 RTM
    rtm = "<p>Requirements are derived from each application's UI, README and behaviour; none of the projects has a formal specification. Test scenario IDs use the requirement's module.</p>" + table(
        ["Req ID", "Project", "Requirement", "Scenario", "Test cases", "Status", "Bugs", "Coverage"],
        [(r["id"], r["project"], esc(r["desc"]), esc(r["module"]), r["tcs"] or "—", r["status"], r["bugs"] or "—", r["coverage"] + (f"<br><small>{esc(r['note'])}</small>" if r["note"] else "")) for r in RTM])
    cov = sum(r["coverage"] != "Not covered" for r in RTM)
    rtm += f"<p><b>Coverage:</b> {cov} of {len(RTM)} requirements covered ({round(100 * cov / len(RTM))}%). Not covered: " + ", ".join(r["id"] for r in RTM if r["coverage"] == "Not covered") + ".</p>"
    write("docs/RTM.html", shell("Requirements Traceability Matrix", "RTM", rtm))

    # ---------------------------------------------------------------- 3 execution report
    sevc = {s: sum(b["severity"] == s for b in BUGS) for s in ["Critical", "Major", "Medium", "Minor"]}
    ex = f"""
<h2>Summary</h2>{table(["Item", "Value"], [("Execution date", "15 December 2026"), ("Build / version", "Production deployments live on 15 Dec 2026 (no version numbers exposed by the apps)"), ("Environment", "Production · Chromium 158 · Playwright 1.63"), ("Total executed", N), ("Passed", P), ("Failed", F), ("Blocked", 0), ("Not executed", 0), ("Pass percentage", f"{100 * P / N:.1f}%"), ("API checks", f"{AP}/{len(API)} passed"), ("Defects identified", f"{sum(b['cycle'] == 'main' for b in BUGS)} in this cycle, plus {sum(b['cycle'] != 'main' for b in BUGS)} from the same-day follow-up session (BUG-08, BUG-09)")])}
<h2>By application</h2>{table(["Application", "Executed", "Passed", "Failed", "Pass %"], [(a, n, p, n - p, f"{100 * p / n:.0f}%") for a, n, p in per])}
<h2>Defects</h2>{table(["ID", "Project", "Title", "Severity", "Priority", "Status"], [(b["id"], b["project"], b["title"], b["severity"], b["priority"], b["status"]) for b in BUGS])}
<p>By severity: {', '.join(f'{k} {v}' for k, v in sevc.items())}.</p>
<h2>Failed cases</h2>{table(["ID", "Scenario", "Actual", "Bug"], [(t["id"], esc(t["scenario"]), esc(t["actual"]), t["bug"]) for t in TCS if t["status"] == "Failed"])}
<h2>Testing limitations</h2>{ul(["Chromium only; Firefox, Safari/WebKit and real devices not tested", "Phones emulated in Chromium", "Production only; no staging environment", "Her Solution tested read-only (reports, SOS and silent alarm excluded)", "BrandAI, CineVault: signed-out flows only", "CineVault and PaySure repository suites not re-run in this cycle", "No response-time measurements"])}
<h2>Final assessment</h2><p><b>TaskFlow:</b> ready from a user's point of view (19/19); fix CI (BUG-03) before relying on automated regression. <b>BevSupply:</b> not ready: no one can sign in (BUG-01) and bulk prices are overcharged (BUG-02). <b>BrandAI:</b> live checks pass and tests pass in CI; fix the Docker step (BUG-06). <b>CineVault:</b> usable; investigate the intermittent hydration error (BUG-07). <b>Her Solution:</b> safety features work as designed; needs a test environment for the alerting paths.</p>"""
    write("docs/Test-Execution-Report.html", shell("Test Execution Report", "Test-Execution-Report", ex))

    # ---------------------------------------------------------------- 4 regression checklist
    mods = {
     "Authentication": ["Valid login lands on the right page", "Wrong password: generic message, no account disclosure", "Empty fields blocked", "Password reset does not reveal unknown e-mails", "Sign-out ends the session server-side (replay old cookie)", "Protected pages redirect when signed out"],
     "User management": ["Registration validates e-mail and password strength", "Duplicate e-mail rejected", "Profile update saves and shows", "Role changes take effect without re-login issues"],
     "Dashboard": ["Loads without console errors", "Figures match the underlying records", "Empty state shown for new users", "Works at 390 px"],
     "Forms": ["Required fields", "Boundary values (dates, numbers, lengths)", "Negative numbers and non-numeric input", "HTML/script in text fields shown as text", "Error messages clear and next to the field"],
     "Search": ["Exact and partial matches", "No results state", "Special characters", "Filters combined with search"],
     "Payments / pricing": ["Tier prices at each boundary (n-1, n)", "Discount codes valid / invalid / expired", "Totals: subtotal, tax, delivery", "Price on product page equals cart and checkout", "Checkout requires sign-in"],
     "Inventory / catalogue": ["Images load (no 404)", "Out-of-stock handling", "Minimum order quantity enforced", "Category pages show only their category"],
     "API endpoints": ["Health check includes dependencies", "Correct status codes (200/400/401/403/404)", "Validation errors list fields", "No stack traces in responses", "Protected endpoints refuse missing/invalid tokens"],
     "Role-based permissions": ["Users cannot open another organization's data by URL", "Lower roles cannot reach admin pages or APIs", "Permission changes apply immediately"],
    }
    reg = "<p>Reusable per module. Tick per release; items marked ★ found or guard a defect in this cycle.</p>"
    star = {"Sign-out ends the session server-side (replay old cookie)", "Tier prices at each boundary (n-1, n)", "Price on product page equals cart and checkout", "Images load (no 404)", "Health check includes dependencies", "Users cannot open another organization's data by URL", "Works at 390 px"}
    for m, items in mods.items():
        reg += f"<h2>{m}</h2>" + table(["", "Check", "Result", "Notes"], [("☐", ("★ " if i in star else "") + esc(i), "", "") for i in items])
    write("docs/Regression-Checklist.html", shell("Regression Testing Checklist", "Regression-Checklist", reg))

    # ---------------------------------------------------------------- 5 API report
    bodies = {"API-04": '{"email":"qa.nobody@example.com","password":"WrongPass123!"}', "API-05": '{"email":"not-an-email"}', "API-07": "{}", "API-08": '{"code":"FAKECODE","subtotal":3}'}
    apir = f"""<p>Base URLs: BevSupply API <code>{D.BS_API}</code>; TaskFlow <code>{D.TF_URL}</code>. Client: Python urllib, run 15 Dec 2026. Script: qa-runs/2026-12-15/scripts/08-api-checks.py.</p>
<h2>Results</h2>{table(["ID", "Endpoint", "Method", "Payload", "Expected", "Actual", "Result"], [(a["id"], esc(a["path"]), a["method"], f"<code>{esc(bodies.get(a['id'], '—'))}</code>", a["expected"], a["actual"], a["status"]) for a in API])}
<h2>Response evidence</h2>{table(["ID", "Response body (truncated)"], [(a["id"], f"<code>{esc(a['body'])}</code>") for a in API])}
<h2>Authentication checks</h2><p>API-06, API-07, API-10 and API-11 send no token or session and correctly receive 401. API-04 (wrong credentials) should be 401 but returns 500 (BUG-01).</p>
<h2>Negative testing</h2><p>API-05 sends an invalid e-mail and receives 400 with field details. API-08 sends an unknown coupon and should receive a 4xx; it receives 500 (BUG-01).</p>
<h2>Analysis</h2><p>Every failure is a request that needs the database; requests rejected before the database answer correctly, and /api/health returns 200 without checking the database. Suspected cause: database access on the API server (not confirmed; no server logs).</p>
<h2>Not covered</h2>{ul(["PUT, PATCH, DELETE (no safe target on production)", "Schema validation", "Response times (not recorded)", "Authorization with valid tokens of different roles"])}"""
    write("docs/API-Test-Report.html", shell("API Test Report", "API-Test-Report", apir))

    # ---------------------------------------------------------------- 6 automation report
    doc = M.DOCUMENTED
    au = f"""
<h2>Framework and stack</h2>{table(["Area", "Tooling"], [("UI automation", "Playwright 1.63 (JavaScript), Chromium 158"), ("API automation", "Python 3 urllib"), ("Evidence", "Screenshot per check, JSON results"), ("CI", "GitHub Actions (repository pipelines)")])}
<h2>Automated scenarios (15 Dec run)</h2>{table(["Script", "Scenarios"], [("01", "Smoke and functional, TaskFlow and BevSupply"), ("02–05", "TaskFlow registration, projects, tasks, sign-out and session replay"), ("06", "BevSupply tier boundaries, cart, coupons"), ("07", "Screen-size matrix: 6 profiles"), ("08", "11 API checks"), ("09", "BrandAI, CineVault, Her Solution smoke")])}
<h2>Execution summary</h2><p>{N} UI cases: {P} passed, {F} failed. {len(API)} API checks: {AP} passed. {len(D.matrix)} screen-size runs.</p>
<h2>Repository suites reviewed (CI and phase reports)</h2>{table(["Project", "Date", "Suite", "Result", "Source"], [(d["project"], d["date"], esc(d["suite"]), f"{d['passed']}/{d['total']}" if d["total"] else f"{d['passed']} passed", esc(d["source"])) for d in doc])}
<h2>Failure details</h2>{table(["Run", "Failure", "Classification"], [("BrandAI CI 49236481626", "Docker build: /app/public not found", "Build failure, not a test failure (BUG-06)"), ("TaskFlow CI 49236596441", "4 tests: ENCRYPTION_KEY must be 32 bytes", "Test setup failure (BUG-03)"), ("Live run E-04, E-10", "HTTP 500 from API", "Product defect (BUG-01)"), ("Live run E-14, E-18", "Tier price not applied", "Product defect (BUG-02)")])}
<h2>Screenshots</h2><p>{SHOTS} screenshots in assets/evidence; checks with no visual result (for example E-04, a network check) are evidenced by the script log.</p>
<h2>Known limitations</h2>{ul(["Scripts are not yet structured as Page Objects", "Chromium only", "No video or trace kept", "Live-site scripts are run manually (need staging + secrets for CI)", "Yora Beauty's 61-test suite has no published run", "Selenium/Java/Cucumber project in progress, not published"])}"""
    write("docs/Automation-Report.html", shell("Automation Testing Report", "Automation-Report", au))
