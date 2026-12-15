# Test Plan — 5C Mentorship (web application)

> **Real historical work**, summarised from my 5C QA documents: `tests/TEST-PLAN.md`, `tests/workbook/cases.json`, `deliverables/07_QA_Testing_Report.md` and the workbook results (private repository `Riham-Awol/mentee-mentor`).

| | |
|---|---|
| **Product** | 5C Mentorship — connects mentees with mentors; paid programs, sessions, messaging, reviews, wallet, refunds, sponsor funding; web + mobile |
| **Live URL** | https://www.5c-mentorship.com/ |
| **Prepared by** | Riham Awol (QA & Development) |
| **Period** | April 2026 (first QA pass) · October 2026 (test workbook) · nightly regression since |

## 1. Objective
Confirm that the platform's critical user journeys work correctly and safely before and after launch, so the owner can make a release decision based on evidence.

## 2. Scope
**In scope:** registration and e-mail verification · login, logout, password reset, sessions · profiles · program discovery, pair-up and approval · PayPal payments (success, failure, duplicates, delayed webhook) · sessions and time zones · reviews and ratings · messaging · mentor earnings, wallet and withdrawals · refunds · sponsor funding · role-based access (mentee, mentor, sponsor, admin) · account deactivation and deletion · interrupted workflows (refresh, lost connection) · mobile journey · cross-browser journey.

**Out of scope:** PayPal's own systems (the PayPal sandbox was used; no real money), and production data (all tests use seeded test accounts).

## 3. Approach
| Activity | How |
|---|---|
| Scripted manual + automated E2E | 43 workbook cases (E2E-001…037, QA-038…040, REG-001…003), each with steps, expected results and severity |
| Before/after runs | Every case run on the build **as received**, defects logged, then re-run **after fixes** |
| Independent cross-checks | Playwright (UI), Selenium (second UI check), Postman/Newman (API), k6 (concurrency), database queries (final state) |
| Exploratory | Interrupted workflows: refresh, double submit, closing the PayPal tab, lost answers (E2E-033) |
| Regression | Related cases re-run after each fix; full regression REG-001/002; nightly CI (REG-003) |

## 4. Test environment
- Local/CI stack: React front end, Node.js/Express API, MongoDB replica set, MailDev test inbox, PayPal **sandbox**.
- Seeded test accounts per role (e.g. `alice.mentee@example.com`, `john.mentor@example.com`, admin) — never real user data.
- Browsers: Chromium, Firefox, WebKit, Microsoft Edge; mobile emulation (Pixel 7, iPhone 13, Pixel 5, iPad Mini; 412/375/360/320 px).
- Tools: Playwright 1.60, Selenium 4.49, Newman 6.2, k6 0.54, OWASP ZAP, axe/Lighthouse, GitHub Actions.

## 5. Entry and exit criteria
- **Entry:** build deployed to the test stack, seed data loaded, smoke test (login, open a program) passes.
- **Exit (QA-040, production readiness):** all Critical/High defects closed and retested; full regression passes; release-readiness criteria scored and signed off by the owner.

## 6. Severity model (QA-039)
| Severity | Meaning |
|---|---|
| Critical | Money, security or data at risk; core journey blocked |
| High | Major feature broken; significant user impact |
| Medium | Partly working; workaround exists |
| Low | Cosmetic or minor inconvenience |

## 7. Evidence required (QA-038)
Each run records date/time, build, browser/device, accounts used, tool results, screenshots and the database state, with a manifest listing every file and its SHA-256 hash.

## 8. Risks
| Risk | Mitigation |
|---|---|
| Tests share one database | Unique test user per case/browser; database snapshot and restore |
| Payment provider timing | PayPal sandbox plus simulated delayed webhooks (E2E-008) |
| Local machine limits during load tests | Results labelled as local; thresholds re-checked in CI |

## 9. Results (summary)
- First QA pass: 15 bugs, all resolved.
- Workbook: 282 defects logged, 281 closed after retest.
- Final regression: 37/38, then 38/38 on the next build; 11 of 12 readiness criteria met (the open item was the supported browser list).
- Nightly regression (14 Dec 2026): unit 168 passed · API 164 passed, 1 skipped · golden-path E2E 13 passed · browser regression 74 Chromium / 53 Firefox / 53 WebKit passed · Newman 29/29 assertions.
