# Test cycle: five live web apps, 15 Dec 2026

The scripts and raw results behind the portfolio's test cases, bug reports and screenshots.

| | |
|---|---|
| **Applications** | TaskFlow (https://shi-task-management-system.vercel.app), BevSupply (https://e-commerce-frontend-eta-lac.vercel.app, API https://bevsupply-api.onrender.com), BrandAI (https://brandai-app.vercel.app), CineVault (https://cinevault-sigma-gold.vercel.app), Her Solution (https://hersolution.vercel.app) |
| **Environment** | Live production sites |
| **Browser** | Chromium 158 (Playwright 1.63), headless. Phones and tablets are **emulated** in Chromium. |
| **Not covered** | Firefox, Safari (WebKit), real mobile devices, payment with a real card |
| **Her Solution** | Tested read-only. No report was submitted, and SOS and the silent alarm were not triggered, because they alert real responders. |
| **Test data** | One test account and workspace, "QA Test Workspace", created on TaskFlow. An `example.com` address was used, so no real person gets e-mails. |

## Results

| Area | Cases | Passed | Failed |
|---|---|---|---|
| TaskFlow UI | 19 | 19 | 0 |
| BevSupply UI | 18 | 12 | 6 |
| BrandAI UI (smoke) | 5 | 5 | 0 |
| CineVault UI | 7 | 6 | 1 |
| Her Solution UI (safety features) | 6 | 6 | 0 |
| API (both apps) | 11 | 7 | 4 |
| Screen sizes (6 per app) | 12 | 6 | 6 (BevSupply broken images) |

The 11 failed checks come down to bugs BUG-01, 02, 04, 05 and 07. Together with BUG-03 and BUG-06, that makes 7 bugs, listed in
[`../../job-applications/manual-qa-tester/03-work-samples/bug-reports.md`](../../job-applications/manual-qa-tester/03-work-samples/bug-reports.md).
BUG-03 (TaskFlow CI) and BUG-06 (BrandAI CI Docker step) were found by reading GitHub Actions logs, not by these scripts.

Raw results: [`results/results.json`](results/results.json) (TaskFlow and BevSupply UI cases), [`results/results-other-apps.json`](results/results-other-apps.json) (BrandAI, CineVault, Her Solution), [`results/api.json`](results/api.json), [`results/matrix.json`](results/matrix.json).

## Re-running

```bash
npm i -D playwright            # Chromium must be installed
export TF_EMAIL=...            # TaskFlow test account (scripts 02, 03, 05)
export TF_PASSWORD=...
node scripts/01-smoke-and-functional.js
node scripts/02-taskflow-register.js      # only once per e-mail address
node scripts/03-taskflow-projects.js
node scripts/04-taskflow-tasks.js
node scripts/05-taskflow-signout.js
node scripts/06-bevsupply-pricing.js
node scripts/07-screen-size-matrix.js
python3 scripts/08-api-checks.py
node scripts/09-brandai-cinevault-hersolution-smoke.js   # read-only; no sign-in needed
```

Scripts 02–04 save and reuse a signed-in session (`tfstate.json`) and the URL of the project they create (`purl.txt`). Each script adds to `results.json` in the current folder, and screenshots go to `shots/`.

Notes:
- These are working scripts from an exploratory test session, not a polished framework. Some selectors are tied to the current page structure.
- After the first run, a few results that the script marked `CHECK` were reviewed by hand and set to PASS or FAIL. For example, the cart total was worked out by hand: $3.00 + 8% tax $0.24 + $12.50 delivery = $15.74. The final statuses are the ones in `results/results.json`.
- The scripts were written with help from Claude (AI assistant). Every result and screenshot was reviewed before publishing.
