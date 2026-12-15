"""Test-design metadata layered on top of the real run records in qa_data.py.

Nothing here changes a result. It adds the information a test-management tool keeps
alongside each record: requirement links, module, test priority, preconditions,
test data, and the defect-tracking fields (severity/priority scale, lifecycle state,
reproducibility, related cases).

Requirements are DERIVED from each application's UI, README and behaviour. None of the
projects has a formal specification, and the portfolio says so wherever they are shown.
"""
import qa_data as D

EXEC_DATE = "2026-12-15"
BUG_DATE = "2026-12-15"

PROJECT_SLUG = {"TaskFlow": "taskflow", "BevSupply": "bevsupply", "BrandAI": "brandai",
                "CineVault": "cinevault", "Her Solution": "her-solution", "PaySure": "paysure",
                "Yora Beauty": "yora-beauty"}

# ---------------------------------------------------------------- requirements (RTM)
# id, app, module, description, linked test cases (UI + API), linked bugs, note
REQS = [
 ("REQ-TF-01", "TaskFlow", "Public pages", "Landing and login pages load without errors on desktop and phone sizes", ["T-01", "T-07"], [], ""),
 ("REQ-TF-02", "TaskFlow", "Authentication", "Login validates empty input and shows a generic error that does not reveal which accounts exist", ["T-02", "T-03"], [], ""),
 ("REQ-TF-03", "TaskFlow", "Password reset", "Password reset does not reveal whether an e-mail address is registered", ["T-05"], [], ""),
 ("REQ-TF-04", "TaskFlow", "Registration", "Registration enforces a strong password and creates the user's workspace", ["T-06", "T-08"], [], ""),
 ("REQ-TF-05", "TaskFlow", "Projects", "Project form requires a name, rejects a deadline before the start date and a negative budget, and stores names safely", ["T-09", "T-10", "T-11", "T-12"], [], ""),
 ("REQ-TF-06", "TaskFlow", "Tasks", "Task form rejects invalid dates and negative hours; new tasks appear in Kanban and Table views", ["T-14", "T-15", "T-16", "T-17"], [], ""),
 ("REQ-TF-07", "TaskFlow", "Access control", "Protected pages require sign-in, and one organization cannot open another organization's workspace", ["T-04", "T-13", "API-10", "API-11"], [], ""),
 ("REQ-TF-08", "TaskFlow", "Session", "Signing out ends the session on the server, so an old session cookie stops working", ["T-18", "T-19"], [], ""),
 ("REQ-TF-09", "TaskFlow", "CI pipeline", "Every push runs the unit, integration and E2E suites in CI", [], ["BUG-03"], "Verified by reviewing the GitHub Actions log, not by a UI test case"),
 ("REQ-TF-10", "TaskFlow", "API", "Health endpoint reports service and database status", ["API-09"], [], ""),
 ("REQ-BS-01", "BevSupply", "Catalogue", "Storefront loads the catalogue with working product images; unknown URLs show a 404 page", ["E-01", "E-04", "E-12"], ["BUG-04"], ""),
 ("REQ-BS-02", "BevSupply", "Search & filter", "Search and category filters return only matching products", ["E-02", "E-03"], [], ""),
 ("REQ-BS-03", "BevSupply", "Cart", "Cart adds items, keeps them after reload and enforces the minimum order quantity", ["E-05", "E-06", "E-07", "E-15"], [], ""),
 ("REQ-BS-04", "BevSupply", "Pricing", "Bulk-tier unit prices apply from each tier's minimum quantity on the product page and in the cart", ["E-14", "E-18"], ["BUG-02"], ""),
 ("REQ-BS-05", "BevSupply", "Discounts", "Unknown discount codes are rejected; valid codes reduce the total", ["E-16", "E-17", "API-08"], ["BUG-01"], ""),
 ("REQ-BS-06", "BevSupply", "Authentication", "Sign-in and registration validate input and give clear errors; checkout requires an account", ["E-08", "E-09", "E-10", "E-11", "API-04", "API-05", "API-06", "API-07"], ["BUG-01"], ""),
 ("REQ-BS-07", "BevSupply", "Responsive", "Pages fit phone widths without horizontal scrolling", ["E-13"], ["BUG-05"], ""),
 ("REQ-BS-08", "BevSupply", "API", "Product, category and health endpoints return their data with the correct status codes", ["API-01", "API-02", "API-03"], ["BUG-01"], ""),
 ("REQ-BA-01", "BrandAI", "Public pages", "Landing page loads without errors and fits a 390 px screen", ["B-01", "B-05"], [], ""),
 ("REQ-BA-02", "BrandAI", "Authentication", "Sign-in validates empty input and shows a generic error for wrong credentials", ["B-02", "B-03"], [], ""),
 ("REQ-BA-03", "BrandAI", "Access control", "Studio pages require sign-in", ["B-04"], [], ""),
 ("REQ-BA-04", "BrandAI", "CI pipeline", "Every push runs the test suites and builds the production image", [], ["BUG-06"], "Verified by reviewing the GitHub Actions log"),
 ("REQ-CV-01", "CineVault", "Home", "Home page loads live movie rows without JavaScript errors and fits a 390 px screen", ["C-01", "C-07"], ["BUG-07"], ""),
 ("REQ-CV-02", "CineVault", "Search & details", "Search finds titles; details show where to watch in Ethiopia", ["C-02", "C-03"], [], ""),
 ("REQ-CV-03", "CineVault", "Trailer", "Trailer opens in a dialog that closes with Esc", ["C-04"], [], ""),
 ("REQ-CV-04", "CineVault", "Access control", "Watchlist requires sign-in; login errors are generic", ["C-05", "C-06"], [], ""),
 ("REQ-HS-01", "Her Solution", "Disguise", "App opens as a working calculator", ["H-01", "H-02"], [], ""),
 ("REQ-HS-02", "Her Solution", "Unlock", "Only the correct PIN unlocks the support app", ["H-03", "H-04"], [], ""),
 ("REQ-HS-03", "Her Solution", "Quick exit", "Quick exit leaves the app instantly", ["H-06"], [], ""),
 ("REQ-HS-04", "Her Solution", "Responsive", "Unlocked app is usable at phone size", ["H-05"], [], ""),
 ("REQ-HS-05", "Her Solution", "Reporting & SOS", "Report submission, SOS and silent alarm", [], [], "Deliberately not tested: these alert real responders. Needs a test environment"),
]

REQ_FOR = {}
for rid, app, mod, desc, tcs, bugs, note in REQS:
    for t in tcs:
        REQ_FOR.setdefault(t, rid)
REQ_BY_ID = {r[0]: r for r in REQS}

# ---------------------------------------------------------------- test-case details
# id: (preconditions, test data, priority)
TC = {
 "T-01": ("Signed out, fresh browser", "—", "High"),
 "T-02": ("Signed out, on /login", "Empty e-mail and password", "Medium"),
 "T-03": ("Signed out, on /login", "qa.nobody@example.com / WrongPass123!", "High"),
 "T-04": ("Signed out", "URL /o/northwind-digital/projects", "High"),
 "T-05": ("Signed out, on the forgot-password page", "Unregistered e-mail address", "High"),
 "T-06": ("Signed out, on /register", "Password \"abc\"", "Medium"),
 "T-07": ("Signed out; window 390×844", "—", "Medium"),
 "T-08": ("Signed out; e-mail not yet registered", "Test account qa.portfolio.test.1215@example.com, workspace \"QA Test Workspace\"", "High"),
 "T-09": ("Signed in as the QA test user", "Project name empty", "Medium"),
 "T-10": ("Signed in as the QA test user", "Start 2027-01-20, deadline 2027-01-10", "Medium"),
 "T-11": ("Signed in as the QA test user", "Budget -500", "Medium"),
 "T-12": ("Signed in as the QA test user", "Name \"QA Smoke <img src=x onerror=alert(1)>\", budget 1000", "High"),
 "T-13": ("Signed in as the QA test user (a different organization)", "URL /o/northwind-digital/dashboard", "High"),
 "T-14": ("Signed in; project from T-12 exists", "Start 2027-01-15, due 2027-01-05", "Medium"),
 "T-15": ("Signed in; project from T-12 exists", "Estimated hours -3", "Medium"),
 "T-16": ("Signed in; project from T-12 exists", "Task \"QA: write login regression checklist\", 4 h", "High"),
 "T-17": ("Task from T-16 exists", "—", "Medium"),
 "T-18": ("Signed in", "—", "High"),
 "T-19": ("Signed in; session cookie copied before sign-out", "tf_session cookie value", "High"),
 "E-01": ("Signed out, fresh browser", "—", "High"),
 "E-02": ("Signed out", "Search term \"cola\"", "Medium"),
 "E-03": ("Signed out", "Category \"water\"", "Medium"),
 "E-04": ("Signed out; DevTools network tab open", "—", "High"),
 "E-05": ("Signed out; cart empty", "Product Classic Cola 330ml Can", "High"),
 "E-06": ("Item added in E-05", "—", "High"),
 "E-07": ("Item in cart", "—", "Medium"),
 "E-08": ("Signed out; item in cart", "—", "High"),
 "E-09": ("Signed out, on /login", "Empty e-mail and password", "Medium"),
 "E-10": ("Signed out, on /login", "qa.nobody@example.com / WrongPass123!", "High"),
 "E-11": ("Signed out, on /register", "E-mail \"not-an-email\"", "Medium"),
 "E-12": ("—", "URL /no-such-page-qa", "Low"),
 "E-13": ("Window 390×844", "—", "Medium"),
 "E-14": ("Signed out; tiers 6+ $0.50, 48+ $0.48, 240+ $0.45", "Quantity 47, then 48", "High"),
 "E-15": ("Signed out, on the product page", "Quantity 3 (minimum is 6)", "Medium"),
 "E-16": ("Item in cart", "Code FAKECODE", "Medium"),
 "E-17": ("6 × Classic Cola in cart ($3.00)", "Code BEV10", "High"),
 "E-18": ("Signed out", "Quantity 48 added to cart", "High"),
 "B-01": ("Signed out, fresh browser", "—", "High"),
 "B-02": ("Signed out, on /login", "Empty e-mail and password", "Medium"),
 "B-03": ("Signed out, on /login", "qa.nobody@example.com / WrongPass123!", "High"),
 "B-04": ("Signed out", "URL /launch", "High"),
 "B-05": ("Window 390×844", "—", "Medium"),
 "C-01": ("Signed out, empty cache", "—", "High"),
 "C-02": ("Signed out", "Search term \"inception\"", "Medium"),
 "C-03": ("Signed out", "Title Inception (2010), region ET", "Medium"),
 "C-04": ("Signed out, on a title page", "—", "Medium"),
 "C-05": ("Signed out", "URL /watchlist", "High"),
 "C-06": ("Signed out, on the login page", "qa.nobody@example.com / wrong password", "High"),
 "C-07": ("Window 390×844", "—", "Medium"),
 "H-01": ("Phone-size window", "—", "High"),
 "H-02": ("Calculator screen", "12 + 30 =", "Medium"),
 "H-03": ("Calculator screen", "PIN 9999", "High"),
 "H-04": ("Calculator screen", "Demo PIN 1234 (published in the project README)", "High"),
 "H-05": ("Unlocked via H-04; window 390 px", "—", "Medium"),
 "H-06": ("Unlocked app", "—", "High"),
}

TYPE_GROUPS = ["Smoke", "Functional", "Negative", "Boundary", "Validation", "Security", "Responsive", "UI", "API / Integration", "Calculation"]
def type_tags(t):
    t = t.lower(); tags = []
    for key, tag in [("smoke", "Smoke"), ("positive", "Functional"), ("safety", "Functional"), ("e2e", "Functional"), ("state", "Functional"),
                     ("negative", "Negative"), ("boundary", "Boundary"), ("validation", "Validation"), ("security", "Security"), ("access", "Security"),
                     ("responsive", "Responsive"), ("ui", "UI"), ("api", "API / Integration"), ("calculation", "Calculation")]:
        if key in t and tag not in tags: tags.append(tag)
    return tags or ["Functional"]

# ---------------------------------------------------------------- defect tracking fields
SEV = {"Critical": "Critical", "High": "Major", "Medium": "Medium", "Low": "Minor"}
PRI = {"P1": "P0", "P2": "P1", "P3": "P2", "P4": "P3"}  # 4-level original scale shifted onto P0–P3
PRI_LABEL = {"P0": "P0 – Immediate", "P1": "P1 – High", "P2": "P2 – Medium", "P3": "P3 – Low"}
BUGX = {
 "BUG-01": dict(module="Authentication / API", repro="Always: every sign-in attempt and every database-backed API request during the 15 Dec run",
                tcs=["E-04", "E-10", "API-02", "API-03", "API-04", "API-08"],
                cause=("Suspected", "Database access on the API server. Requests rejected before the database (validation 400, missing token 401) behave correctly, and /api/health does not check the database. Not confirmed: no access to server logs.")),
 "BUG-02": dict(module="Pricing / Cart", repro="Always: 48 and 240 units at every attempt",
                tcs=["E-14", "E-18"],
                cause=("Identified in code review", "The tier table is only displayed; the subtotal in ProductDetail.tsx and the cart total in store/cart.ts both use the base unit price. To be confirmed by the fix and retest.")),
 "BUG-03": dict(module="CI pipeline", repro="Always: every CI run on main since 10 Dec 2026",
                tcs=[], cause=("Confirmed by log", "The CI error says ENCRYPTION_KEY must be 32 bytes; the value in ci.yml decodes to 30 bytes.")),
 "BUG-06": dict(module="CI pipeline / Docker", repro="Always: every CI run in the visible history",
                tcs=[], cause=("Confirmed by log", "Docker build fails on COPY of /app/public; the repository has no public/ folder.")),
 "BUG-07": dict(module="Home page rendering", repro="Intermittent: 2 of 8 fresh page loads",
                tcs=["C-01"], cause=("Suspected", "A value that differs between the server and the browser render (for example time or a random hero pick). Not confirmed.")),
 "BUG-04": dict(module="Catalogue images", repro="Always: at all 6 screen sizes tested",
                tcs=["E-01"], cause=("Observed", "The two image URLs return HTTP 404 from images.unsplash.com.")),
 "BUG-05": dict(module="Responsive layout", repro="Always in a 390 px desktop window; not reproduced in emulated Pixel 7 / iPhone 13",
                tcs=["E-13"], cause=("Observed", "The Zone A/B/C cards end at 394 px.")),
 "BUG-08": dict(module="Finance / Expenses (role permissions)", repro="Always: 6 of 6 attempts for the Developer role; 0 of 12 for Owner, Project Manager and Viewer",
                tcs=["RBAC Developer → Finance"], cause=("Suspected", "Code review: for roles without project.view_all the finance filter adds projectId: null, but PaymentSchedule.projectId is a required column. Not confirmed: no access to server logs.")),
 "BUG-09": dict(module="Projects / form validation", repro="Always: 151 and 302 characters rejected, 150 accepted",
                tcs=["X-03", "X-03-150", "X-03-151"], cause=("Suspected", "Code review: str() in src/lib/validation.js sets \"Required\" as the error for every issue on the field, including the maximum length.")),
}

# Where each defect was found, what it does to users, why it has its severity, and a suggested fix.
# Severity scale (Phase 4): Critical = application-wide failure, serious data loss or major security failure;
# Major = important functionality broken for users; Medium = partly broken or has a workaround;
# Minor = small visual or usability issue with limited impact. Priority (P0–P3) is about fix order, set separately.
IMPACT = {
 "BUG-01": dict(found="15 Dec cycle: UI script + API checks",
                impact="No customer can sign in or register, so nobody can place an order. The shop still looks normal because the storefront falls back to a built-in catalogue, which hides the outage.",
                why="Critical: the core purchase flow fails for every user, every time, with no workaround.",
                fix="Restore the API's database connection (check the connection string and database availability), and make /api/health check the database so monitoring catches this."),
 "BUG-02": dict(found="15 Dec cycle: UI script (boundary values 47 / 48)",
                impact="Wholesale customers pay the base price although a lower bulk price is advertised; on 240+ units the overcharge grows. Risk of complaints and refunds.",
                why="Major: money is calculated wrongly for an advertised feature; there is a workaround only in the sense of not buying in bulk.",
                fix="Use the matching tier price in the product-page subtotal and in the cart total (one shared price function), and add a unit test at each tier boundary."),
 "BUG-03": dict(found="CI log review (GitHub Actions), 14 Dec",
                impact="No direct user impact today, but E2E and Docker checks have not run since 10 Dec, so regressions can reach production unnoticed.",
                why="Medium: a safety net is broken; the product works and tests can still be run by hand.",
                fix="Generate a valid 32-byte test key (openssl rand -base64 32) for ci.yml and re-run the pipeline."),
 "BUG-06": dict(found="CI log review (GitHub Actions), 14 Dec",
                impact="No user impact. Every run is red, so a real test failure would not stand out and the production image is never built in CI.",
                why="Medium: the release check is broken but the tests themselves pass and a workaround exists.",
                fix="Add public/.gitkeep or remove the COPY line from the Dockerfile."),
 "BUG-08": dict(found="Role-based access session (script 10), investigated with script 11",
                impact="Developers, QA testers and team leads cannot submit or track their own expenses: the page they are sent to crashes. Owners and managers are not affected, so the team may not notice.",
                why="Major: an important workflow is completely broken for three default roles, with no workaround inside their role.",
                fix="Build the finance project filter per model (do not add projectId: null for PaymentSchedule), or skip loading payment schedules when the user cannot view finance; add a test that opens /finance/expenses as each default role."),
 "BUG-09": dict(found="Exploratory session (script 13), confirmed at the 150 / 151 boundary",
                impact="A user who types a long name is told the field is \"Required\" while it is full, and has to guess what is wrong.",
                why="Minor: misleading message with limited impact; the user can recover by shortening the name.",
                fix="Only use the custom \"Required\" message for the empty case (min), and let max() report \"150 characters or fewer\"; show a character counter."),
 "BUG-07": dict(found="15 Dec cycle: console during smoke test (2 of 8 loads)",
                impact="Users see a normal page; React discards the server HTML and re-renders, which slows the first load.",
                why="Minor: intermittent, invisible to users, small performance cost.",
                fix="Render time- or random-dependent values only in the browser (useEffect), or pass the same value from server to client."),
 "BUG-04": dict(found="15 Dec cycle: UI script and screen-size matrix",
                impact="Two products show an empty image box, which looks unprofessional and may reduce sales of those items.",
                why="Minor: visual issue on two products; buying still works.",
                fix="Replace the two image URLs and add a placeholder image for any image that fails to load."),
 "BUG-05": dict(found="15 Dec cycle: screen-size matrix",
                impact="On a narrow window the page can be nudged 4 px sideways, which feels loose on touch screens.",
                why="Minor: cosmetic, no function affected.",
                fix="Let the Zone cards shrink (min-width: 0 / max-width: 100%) or reduce their gap on narrow screens."),
}
LIFECYCLE = ["New", "Assigned", "In Progress", "Fixed", "Retest", "Verified", "Closed"]
SIDE_STATES = ["Reopened", "Rejected", "Duplicate", "Deferred"]

FOLLOW_UP = {"BUG-08", "BUG-09"}  # found in the same-day follow-up session (scripts 10–14), kept apart from the main-cycle totals
def bug_records():
    out = []
    for b in D.bugs:
        x = BUGX[b["id"]]
        out.append(dict(id=b["id"], project=b["app"], title=b["title"], module=x["module"],
                        severity=SEV[b["sev"]], severity_original=b["sev"], priority=PRI[b["pri"]], priority_original=b["pri"],
                        status="New", status_note="No fix deployed yet", retest="Not retested (no fix deployed)",
                        date=BUG_DATE, env=b["env"], device=b["dev"], pre=b["pre"], steps=b["steps"], expected=b["exp"], actual=b["act"],
                        notes=b["notes"], repro=x["repro"], related=x["tcs"], cause_label=x["cause"][0], cause=x["cause"][1],
                        shots=b["shots"], log=b.get("link"), found=IMPACT[b["id"]]["found"], impact=IMPACT[b["id"]]["impact"],
                        why=IMPACT[b["id"]]["why"], fix=IMPACT[b["id"]]["fix"], report_status=b["status"],
                        cycle="follow-up" if b["id"] in FOLLOW_UP else "main",
                        cycle_label="Follow-up session, 15 Dec 2026" if b["id"] in FOLLOW_UP else "Main test cycle, 15 Dec 2026"))
    return out

def tc_records():
    out = []
    for r in D.results:
        pre, data, pri = TC[r["id"]]
        out.append(dict(id=r["id"], project=r["app"], scenario=r["title"], req=REQ_FOR.get(r["id"], ""),
                        module=REQ_BY_ID[REQ_FOR[r["id"]]][2] if r["id"] in REQ_FOR else "",
                        type=D.types[r["id"]], tags=type_tags(D.types[r["id"]]), pre=pre, data=data,
                        steps=r["steps"], expected=r["expected"], actual=r["actual"],
                        status={"PASS": "Passed", "FAIL": "Failed"}[r["status"]], priority=pri, date=EXEC_DATE,
                        evidence=D.shot_path(r), bug=D.bug_for.get(r["id"], ""), method="Automated (Playwright script, reviewed manually)"))
    return out

def api_records():
    return [dict(id=a["id"], project=a["app"], method=a["method"], path=a["path"], check=a["desc"], expected=a["expected"],
                 actual=a["status"], body=a["body"], status={"PASS": "Passed", "FAIL": "Failed"}[a["result"]], date=EXEC_DATE,
                 req=REQ_FOR.get(a["id"], ""), bug="BUG-01" if a["result"] == "FAIL" else "") for a in D.api]

# Results documented in other repositories (not part of the 15 Dec run). Shown separately.
DOCUMENTED = [
 dict(project="PaySure", date="2026-12-02", source="PHASE_1_TEST_REPORT.md", suite="HTTP route checks", passed=9, total=9),
 dict(project="PaySure", date="2026-12-02", source="PHASE_1_TEST_REPORT.md", suite="Browser checks (desktop + mobile)", passed=20, total=20),
 dict(project="PaySure", date="2026-12-02", source="PHASE_2_TEST_REPORT.md", suite="Integration, tenant isolation (Vitest) — earlier phase snapshot", passed=64, total=64, superseded=True),
 dict(project="PaySure", date="2026-12-02", source="PHASE_2_TEST_REPORT.md", suite="Auth / tenancy E2E", passed=35, total=35),
 dict(project="PaySure", date="2026-12-02", source="PHASE_4_TEST_REPORT.md", suite="Integration (Vitest) — earlier phase snapshot", passed=108, total=108, superseded=True),
 dict(project="PaySure", date="2026-12-02", source="PHASE_4_TEST_REPORT.md", suite="Verification E2E (5 runs)", passed=30, total=30),
 dict(project="PaySure", date="2026-12-02", source="PHASE_5_TEST_REPORT.md", suite="Integration (Vitest), latest phase", passed=145, total=145),
 dict(project="PaySure", date="2026-12-02", source="PHASE_5_TEST_REPORT.md", suite="Receipts E2E, file upload + scan", passed=24, total=24),
 dict(project="BrandAI", date="2026-12-14", source="GitHub Actions run 49236481626", suite="Unit (Vitest)", passed=193, total=193),
 dict(project="BrandAI", date="2026-12-14", source="GitHub Actions run 49236481626", suite="Integration (Vitest)", passed=150, total=150),
 dict(project="BrandAI", date="2026-12-14", source="GitHub Actions run 49236481626", suite="Playwright E2E (passed count; total not shown in log summary)", passed=47, total=None),
 dict(project="TaskFlow", date="2026-12-14", source="GitHub Actions run 49236596441", suite="Unit + integration (Vitest)", passed=161, total=165),
]
