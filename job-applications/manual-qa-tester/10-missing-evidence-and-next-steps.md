# Missing Evidence and Next Steps

## Gaps (provide, or leave clearly marked)
| Item | Status | What to do |
|---|---|---|
| **qa-automation-learning** (Java, Selenium, Cucumber, Maven, SauceDemo) | Not in your GitHub account | Push it, re-run it, and send the link. Until then the portfolio lists Java/Cucumber as "learning" and shows no results |
| **Digital lending application QA** | No evidence found in any repository | Removed from the portfolio. Add sanitized samples later **only if your agreement allows it** |
| **Firefox / Safari** | The 15 Dec cycle ran in Chromium only | Run the same scripts with `npx playwright install firefox webkit`, or test by hand, and add the results to the matrix |
| **Real devices** | All phone and tablet results are emulated | Test TaskFlow and BevSupply on your own phone; record a 2–3 minute video |
| **Screen recordings** | None | One short bug-reproduction video (e.g. BUG-02: 47 vs 48 units) adds a lot; the posting asks for recordings |
| **Retests** | All 7 bugs are open | Fix them (or have them fixed), re-run the scripts, and update the statuses: "found → fixed → retested" is the strongest story |
| **Yora Beauty test results** | 61 Playwright tests exist, but no recorded run | Run them once and save the report |
| **CineVault test suites** | Its README documents 24 unit tests, 67 API checks and 17 Playwright UI flows; these were not re-run in this cycle | Run them once and save the output before quoting the numbers in an interview |
| **BrandAI / CineVault / Her Solution depth** | 18 smoke and safety cases only, no signed-in flows | Create test accounts and add signed-in cases (studios, watchlist, report flow on a test environment) |
| **Education wording** | Your developer CV says "University of Technology and Innovation, expected Sept 2026"; your certificate says HiLCoE, 16 March 2026 | The QA CV uses the certificate. Update the developer CV so they match |

## Clean-up on your live sites
- BrandAI, CineVault and Her Solution: no data was created. Only a failed login with an `example.com` address was tried on BrandAI and CineVault.
- TaskFlow production now has a test account and workspace, **"QA Test Workspace"**, with a project named `QA Smoke <img src=x onerror=alert(1)>` (an HTML-injection check; it rendered safely as text). Keep it for retesting or delete it from the admin console.
- BevSupply: no account was created (sign-in and sign-up were failing; see BUG-01).

## About AI assistance (be ready for this)
The test scripts in `qa-runs/2026-12-15` were written with help from Claude, and the portfolio says so. Before applying, **re-run the cycle yourself** and reproduce BUG-01, BUG-02 and BUG-05 by hand, so you can explain every test and bug in your own words. The CTO may pick one at random.

## Before you apply — in order
1. Read every page of the portfolio and the work samples; reproduce 2–3 bugs yourself.
2. Turn on the website: make **QAPortfolio** public (Settings → General → Danger Zone → Change visibility), then Settings → Pages → Source: **GitHub Actions**. The included workflow publishes the site to https://riham-awol.github.io/QAPortfolio/ on every push to `main`.
3. Add qa-automation-learning (or remove the mention).
4. Turn on 2FA everywhere (see 08-contractor-readiness-checklist.md).
5. Test on your own phone and record one video.
6. Practise the AI interview answers out loud (05), and do the trial-task practice once (06).
7. Apply before **13 February 2027** with: portfolio link, CV PDF, work sample PDF.
