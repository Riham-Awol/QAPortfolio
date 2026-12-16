# Paid client projects: test results (summary)

Two paid freelance projects. Both repositories are private to the clients' work, so this folder
keeps a summary of the results instead of the reports themselves. No client data, member data,
credentials or internal business rules are copied here.

Prepared on 16 Dec 2026 from the project records listed under each heading.

The tests in both projects were written and run with AI-assisted automation (Claude Code) on my
behalf; each 5C run report records "Executed by: Claude Code (automated), on behalf of Riham Awol".

---

## 1. 5C Mentorship (www.5c-mentorship.com)

Mentorship marketplace: mentee and mentor registration, programs, PayPal payments, sessions,
reviews, mentor payouts.

Source: the project's test workbook (`tests/workbook`: case reports, defect register
`results/DEFECTS.json`, regression reports REG-001 to REG-003). Runs dated 2 to 13 Oct 2026 (UTC).

| Item | Result |
|---|---|
| Workbook | 44 cases: 37 end-to-end (E2E-001 to E2E-037), 3 QA-process (QA-038 to QA-040), 3 regression (REG-001 to REG-003), 1 setup (SETUP-001) |
| End-to-end cases | All 37 failed on the build as received; all 37 pass after the fixes. E2E-035 (cross-browser): Chromium and WebKit pass; Firefox could not be run (blocked) and the client deferred it to the next version |
| Defects logged | 282: Critical 59, High 87, Medium 86, Low 50 (237 product, 30 test tooling, 15 process). Priority was not recorded |
| Defects closed | 281 closed after a retest; 1 (DEF-010-05, Medium) fixed and verified by code review only, with no retest run |
| REG-001 final regression (13 Oct) | 37 of 38 cases pass; release gate NOT PRODUCTION READY, 7 of 12 criteria (open pay-rule decision) |
| REG-002 after the client's pay-rule decision (13 Oct) | 38 of 38 cases pass (2,098 steps); release gate 11 of 12 (browser list still open) |
| After the client's browser decision (13 Oct) | Release gate PRODUCTION READY, 12 of 12 |
| REG-003 CI on GitHub (13 Oct) | Nightly Regression had failed every night since September; after the repair, run #134 passes: unit 153/153, API and E2E suites, 74 legacy Chromium tests, Newman 29/29. Weekly Load & Security had failed on all 19 runs; run #20 passes: k6 stress 94,615 checks with 0 errors (p95 24 ms), OWASP ZAP no High alert |
| Payments | Tested without live payment credentials. Switching on live PayPal and Stripe was left to the client |

Screenshots used on the portfolio come from the workbook evidence and use test accounts only
(DEF-034-03 before and after at 320 px; a WebKit payment confirmation). The home-page screenshot
is of the public site, taken on 16 Dec 2026.

---

## 2. Matrimonial platform (Mawaddah)

Bilingual (English / Amharic) matrimonial platform that runs several matrimonial sites from one
deployment. React, Node.js / Express, PostgreSQL.

Source: GitHub Actions workflow "CI", run 45984458213, triggered 27 Nov 2026 10:43 UTC on the
pull-request branch `claude/famour-handover-fixes` (commit 0d0e891). Counts copied from the job logs.

| Job | Conclusion | Result in the log |
|---|---|---|
| E2E workbook (42 cases) | success | Playwright: 74 passed (3.2 min) |
| API tests (Newman) | success | 24 assertions executed, 0 failed |
| Unit tests | success | 15 tests, 15 pass, 0 fail |
| Selenium golden path | success | 3 checks pass: member registered (HTTP 201), revenue reconciles to the cent, search shows member cards |
| Cross-browser golden path | success | Chromium, Firefox, WebKit: 3 passed; Microsoft Edge: 1 passed |
| k6 load & concurrency | success | 30 virtual users for 1 min: 1,813 iterations, 0% failed requests, p95 1.46 ms |
| Build & test (k6 browse) | success | 2,220 checks, 100% passed, 0% failed requests |
| OWASP ZAP baseline | failure | Scan: 0 failures, 6 warnings, 65 passed. The job failed after the scan, when it uploaded its report (invalid artifact name) |

All runs were against a local test server and test database in CI, not the live site.

Later runs on the main branch (30 Nov 2026) did not all pass: the unit, Newman and k6 jobs
passed; the Selenium, cross-browser, E2E workbook and build jobs failed at browser-installation or
report-upload steps, and the ZAP job failed at its scan step. Those failures were not investigated here.
