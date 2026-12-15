"""Single source of truth for the portfolio: results of the 15 Dec 2026 test run."""
import json
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "qa-runs/2026-12-15/results/")
RUN_DATE = "15 Dec 2026"
TF_URL = "https://shi-task-management-system.vercel.app"
BS_URL = "https://e-commerce-frontend-eta-lac.vercel.app"
BS_API = "https://bevsupply-api.onrender.com"
TF_REPO = "https://github.com/Riham-Awol/Task-Management-System"
BS_REPO = "https://github.com/Riham-Awol/E-Commerce"
TF_CI_RUN = TF_REPO + "/actions/runs/49236596441"

results = json.load(open(Q + "results.json")) + json.load(open(Q + "results-other-apps.json"))
api = json.load(open(Q + "api.json"))
matrix = json.load(open(Q + "matrix.json"))

# evidence file for each test case (screenshots were renamed to .jpg in assets/evidence/<app>/)
def shot_path(r):
    if not r.get("shot"):
        return None
    name = r["shot"][:-4]
    if name.startswith("BUG-03-zone"):
        return "bevsupply/BUG-05-zone-cards-overflow-390.jpg"
    folder = {"T-": "taskflow/", "E-": "bevsupply/", "B-": "brandai/", "C-": "cinevault/", "H-": "hersolution/"}[r["id"][:2]]
    return folder + name + ".jpg"

bugs = [
 dict(id="BUG-01", app="BevSupply",
      title="Sign-in always fails with \"Internal server error\": every API call that reads the database returns HTTP 500",
      sev="Critical", pri="P1", status="Open — reported to developer",
      env=f"Production · {BS_URL} · API {BS_API} · {RUN_DATE}",
      dev="Chromium 158, Windows-size desktop 1366×900; reproduced from the API with plain HTTP requests",
      pre="Signed out. Any e-mail address (registered or not).",
      steps=["Open /login", "Enter any e-mail and password (e.g. qa.nobody@example.com / WrongPass123!)", "Click <b>Sign in</b>"],
      exp="Signed in, or a clear message such as \"Incorrect e-mail or password\" (HTTP 401)",
      act="Red banner \"Internal server error\". The API returns HTTP 500 for /api/auth/login, /api/products, /api/categories and /api/coupons/validate, while /api/health still answers 200 OK.",
      notes="Requests rejected <i>before</i> the database (validation → 400, missing token → 401) behave correctly, so the fault is in the database connection on the API server. The storefront hides it by falling back to its built-in catalogue, so the shop looks normal until someone tries to sign in, which means no customer can place an order. Suggest also making /api/health check the database.",
      shots=[("bevsupply/E-10-login-wrong.jpg", "Sign-in page after submitting: \"Internal server error\"")]),
 dict(id="BUG-02", app="BevSupply",
      title="Bulk-tier prices are advertised on the product page but never charged",
      sev="High", pri="P2", status="Open — reported to developer",
      env=f"Production · {BS_URL} · {RUN_DATE}", dev="Chromium 158, desktop 1366×900",
      pre="Signed out (cart works without an account). Product: Classic Cola 330ml Can (tiers: 6+ $0.50, 48+ $0.48, 240+ $0.45).",
      steps=["Open /product/classic-cola-330ml-can", "Set quantity to 47 and note the subtotal", "Set quantity to 48 and note the subtotal", "Click <b>Add to cart</b> and open the cart"],
      exp="47 units = $23.50 (47 × $0.50); 48 units = $23.04 (48 × $0.48) on the product page and in the cart",
      act="48 units = $24.00 on the product page and $24.00 in the cart: the 48+ tier price is never applied (same for 240+).",
      notes="Customers are shown a wholesale discount they do not get, and pay more than the price on the page. In the code the tier table is only displayed: the subtotal (ProductDetail.tsx) and the cart total (store/cart.ts) both use the base unit price.",
      shots=[("bevsupply/E-14-bulk-tier-48.jpg", "Product page: 48 units, tier says $0.48, subtotal still $24.00"), ("bevsupply/E-18-cart-48-units.jpg", "Cart: 48 units charged at $0.50 = $24.00")]),
 dict(id="BUG-03", app="TaskFlow",
      title="CI pipeline has failed on every push since 10 Dec 2026: the test encryption key is the wrong length, so E2E and Docker checks never run",
      sev="Medium", pri="P2", status="Open — reported to developer",
      env=f"GitHub Actions · workflow CI · run 49236596441 on main (commit 02e66e3), 14 Dec 2026",
      dev="ubuntu-latest runner, Node 22, PostgreSQL 16",
      pre="Any push to the repository",
      steps=["Push a commit (or open the latest CI run)", "Open the <b>test</b> job → step \"Unit and integration tests\""],
      exp="165/165 unit and integration tests pass; the E2E and Docker jobs then run",
      act="161 passed, 4 failed (two-factor authentication and secret encryption tests): \"Error: ENCRYPTION_KEY must be 32 bytes (base64 or 64 hex characters).\" The e2e and docker jobs are skipped. All 31 CI runs on main since 10 Dec 2026 are red.",
      notes="The value in .github/workflows/ci.yml (<code>ci-only-not-a-secret-ci-only-not-a-secret==</code>) decodes to 30 bytes, not 32. This is a test-setup problem, not a product bug, but it means regressions currently reach production without the automated safety net. Fix: generate the CI key with <code>openssl rand -base64 32</code>.",
      link=TF_CI_RUN, shots=[]),
 dict(id="BUG-06", app="BrandAI",
      title="CI is red although the test jobs pass: the Docker build copies a public/ folder that does not exist",
      sev="Medium", pri="P3", status="Open — reported to developer",
      env="GitHub Actions · workflow CI · run 49236481626 (commit 67f292e), 14 Dec 2026",
      dev="ubuntu-latest runner, Docker Buildx",
      pre="Any push to the repository",
      steps=["Open the latest CI run", "Check the <b>test</b> job, then the <b>docker</b> job → step \"Build the production image\""],
      exp="Tests pass and the production image builds, so the run is green",
      act="The test jobs pass (unit 193/193, integration 150/150, Playwright E2E 47 passed; the log summary does not show the E2E total), but the Docker build fails: \"/app/public\": not found. Every CI run in the visible history is red for this reason, so a real test failure would not stand out.",
      notes="The Dockerfile has <code>COPY --from=build /app/public ./public</code>, but the repository has no <code>public/</code> folder. Fix: add an empty <code>public/.gitkeep</code>, or remove that line.",
      link="https://github.com/Riham-Awol/BrandAI/actions/runs/49236481626", shots=[]),
 dict(id="BUG-08", app="TaskFlow",
      title="Developer (and other roles without \"view all projects\") get an \"Unexpected error\" page when opening Finance / My expenses",
      sev="High", pri="P2", status="New — found 15 Dec 2026 in the role-based access session; not yet sent to the developer",
      env=f"Production · {TF_URL} · QA Test Workspace · {RUN_DATE}",
      dev="Chromium 158, desktop 1366×900; role Developer (invited test user qa.rbac.dev.1215@example.com)",
      pre="Signed in as a member whose role has <i>expense.submit</i> but not <i>project.view_all</i> (default roles: Developer, QA Tester, Team Lead).",
      steps=["Sign in as the Developer test user", "Open <b>Finance</b> (/o/qa-test-workspace/finance), or go straight to /finance/expenses"],
      exp="The \"My expenses\" page opens so the member can submit and track their own expenses (the role has expense.submit and the Finance menu shows a \"My expenses\" tab for it)",
      act="Finance redirects to /finance/expenses, which shows \"Something went sideways. Unexpected error\" (reference 2226891792). The document returns HTTP 200; the console shows \"Minified React error #441\". Owner and Project Manager open the same page normally; Viewer gets the correct \"You don't have access\" message.",
      notes="Reproduced 6 of 6 times (3 attempts × 2 URLs) with the same error reference. Not reproduced for Owner, Project Manager or Viewer, which isolates it to roles without <i>project.view_all</i>. <b>Suspected cause (code review, not confirmed by server logs):</b> for those roles the finance filter adds <code>projectId: null</code>, but <code>PaymentSchedule.projectId</code> is a required column, so the payment-schedule query on this page is invalid. Users in these roles cannot submit or track expenses at all, and have no workaround.",
      shots=[("taskflow/RB-02-dev-finance.jpg", "Developer opens Finance: \"Unexpected error\" page"), ("taskflow/INV-owner-finance.jpg", "Same page as Owner: renders normally"), ("taskflow/INV-viewer-finance.jpg", "Viewer (no expense permission): correct \"You don't have access\" message")]),
 dict(id="BUG-09", app="TaskFlow",
      title="A project name longer than 150 characters is rejected with the message \"Required\" instead of saying it is too long",
      sev="Low", pri="P3", status="New — found 15 Dec 2026 in the exploratory session; not yet sent to the developer",
      env=f"Production · {TF_URL} · QA Test Workspace · {RUN_DATE}", dev="Chromium 158, desktop 1366×900; role Organization Owner",
      pre="Signed in as a member who can create projects.",
      steps=["Open <b>Projects → New project</b>", "Enter a project name of 151 characters", "Click <b>Create project</b>"],
      exp="A message such as \"Project name must be 150 characters or fewer\"",
      act="The field turns red with \"Required\", although it is filled in. A name of exactly 150 characters is saved; 151 is rejected (302 also rejected).",
      notes="Boundary found during exploratory testing, then confirmed at 150 / 151. <b>Suspected cause (code review):</b> <code>str()</code> in src/lib/validation.js passes the message \"Required\" as the schema's error for every issue, so the length error is also shown as \"Required\". Probably affects every text field built with <code>str()</code> (not verified field by field). A user can recover by shortening the name, but nothing tells them to.",
      shots=[("taskflow/X-03-151-chars.jpg", "151-character name: \"Required\" under a filled field")]),
 dict(id="BUG-07", app="CineVault",
      title="Home page sometimes throws React error #418 (hydration mismatch)",
      sev="Low", pri="P3", status="Open — reported to developer",
      env=f"Production · https://cinevault-sigma-gold.vercel.app · {RUN_DATE}", dev="Chromium 158, desktop 1366×900, fresh browser profile each time",
      pre="Signed out, empty cache",
      steps=["Open the home page in a fresh browser", "Watch the console", "Repeat 8 times"],
      exp="No JavaScript errors", act="\"Minified React error #418\" on 2 of 8 loads: the HTML from the server did not match what React rendered in the browser. The page still looks right to the user.",
      notes="Intermittent, so I recorded the rate (2/8). Typical causes are values that differ between server and browser, such as the current time or a random pick for the rotating hero. React throws away the server HTML and re-renders, which costs load time. Cause not confirmed yet.",
      shots=[("cinevault/C-01-home.jpg", "Home page (the error is in the console, not visible on screen)")]),
 dict(id="BUG-04", app="BevSupply",
      title="Two product photos are broken (Isotonic Sports Blue 500ml, Sparkling Grape 275ml)",
      sev="Low", pri="P3", status="Open — reported to developer",
      env=f"Production · {BS_URL} · {RUN_DATE}", dev="Chromium 158; seen at every screen size tested",
      pre="—", steps=["Open /product/isotonic-sports-blue-500ml", "Look at the main image and the thumbnails"],
      exp="Product photo shown", act="Empty white image area with only the alt text. The image addresses (images.unsplash.com/photo-1596803244897-… and photo-1625740822008-…) return 404. Also visible on the home page and product list.",
      notes="The thumbnail images also have empty alt text, so a screen reader user cannot tell them apart.",
      shots=[("bevsupply/BUG-04-broken-product-image.jpg", "Product page with the broken photo")]),
 dict(id="BUG-05", app="BevSupply",
      title="Home page is 4 px wider than a 390 px window, so it can be scrolled sideways",
      sev="Low", pri="P4", status="Open — reported to developer",
      env=f"Production · {BS_URL} · {RUN_DATE}", dev="Chromium 158, desktop browser window resized to 390×844. Not reproduced in emulated Pixel 7 / iPhone 13.",
      pre="—", steps=["Open the home page in a 390 px wide window", "Scroll to \"Delivery coverage & routes\"", "Swipe or scroll sideways"],
      exp="No horizontal scrolling", act="The page moves 4 px sideways; the Zone A/B/C cards end at 394 px.",
      notes="Cosmetic, but sideways wobble is noticeable on touch screens.",
      shots=[("bevsupply/BUG-05-zone-cards-overflow-390.jpg", "390 px window scrolled sideways: white strip on the right")]),
]

def counts(app):
    rs = [r for r in results if r["app"] == app]
    return len(rs), sum(r["status"] == "PASS" for r in rs), sum(r["status"] == "FAIL" for r in rs)

# What each case checks (type), for the tables
types = {
 "T-01":"Smoke","T-02":"Validation / negative","T-03":"Negative / security","T-04":"Security / access","T-05":"Security / negative",
 "T-06":"Validation / boundary","T-07":"Responsive","T-08":"Positive / E2E","T-09":"Validation","T-10":"Boundary / negative",
 "T-11":"Boundary / negative","T-12":"Positive + security (XSS)","T-13":"Security / multi-tenant","T-14":"Boundary / negative",
 "T-15":"Boundary / negative","T-16":"Positive","T-17":"Positive / UI","T-18":"Security / session","T-19":"Security / session",
 "E-01":"Smoke","E-02":"Positive","E-03":"Positive","E-04":"API / integration","E-05":"Positive","E-06":"Calculation",
 "E-07":"Positive / state","E-08":"Negative / access","E-09":"Validation","E-10":"Negative","E-11":"Validation",
 "E-12":"Negative","E-13":"Responsive","E-14":"Boundary / calculation","E-15":"Boundary","E-16":"Negative","E-17":"Calculation",
 "E-18":"Calculation",
 "B-01":"Smoke","B-02":"Validation","B-03":"Negative / security","B-04":"Security / access","B-05":"Responsive",
 "C-01":"Smoke","C-02":"Positive","C-03":"Positive","C-04":"UI / accessibility","C-05":"Security / access","C-06":"Negative / security","C-07":"Responsive",
 "H-01":"Safety feature","H-02":"Positive","H-03":"Negative / security","H-04":"Positive","H-05":"Responsive","H-06":"Safety feature",
}
bug_for = {"C-01":"BUG-07","E-01":"BUG-04","E-04":"BUG-01","E-10":"BUG-01","E-13":"BUG-05","E-14":"BUG-02","E-18":"BUG-02"}

APPS = ["TaskFlow", "BevSupply", "BrandAI", "CineVault", "Her Solution"]
