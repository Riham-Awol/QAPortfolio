# Test Plan — TaskFlow and BevSupply (live web applications)

> **Real work.** This plan was used for the test cycle of 15 Dec 2026. Results: [test-cases.md](test-cases.md), [bug-reports.md](bug-reports.md), scripts in [`qa-runs/2026-12-15`](../../../qa-runs/2026-12-15/).

| | TaskFlow | BevSupply |
|---|---|---|
| **Product** | Project & task management system for software teams (multi-company, roles, projects, tasks, time, finance) | B2B e-commerce store for a drinks distributor (catalogue, bulk pricing, cart, coupons, checkout) |
| **Live URL** | https://shi-task-management-system.vercel.app | https://e-commerce-frontend-eta-lac.vercel.app (API: https://bevsupply-api.onrender.com) |
| **Stack** | Next.js, PostgreSQL, Prisma | Next.js storefront, Express API, MySQL |
| **Prepared by** | Riham Awol | Riham Awol |
| **Test date** | 15 Dec 2026 | 15 Dec 2026 |

## 1. Objective
Check that the main user journeys of both live applications work correctly and safely, and report anything that would hurt a real user, with enough evidence for a developer to fix it straight away.

## 2. Scope
**In scope**
- **TaskFlow:** landing page; registration (incl. weak password); login (empty, wrong credentials); forgot password; protected pages while signed out; creating projects (required fields, date and budget boundaries, HTML in names); creating tasks (date and hours boundaries); Kanban and Table views; sign-out and session revocation; access to another company's workspace; responsive layout.
- **BevSupply:** home page; search; category filter; product page; add to cart; cart totals, tax and delivery; cart persistence; quantity minimum and bulk-tier boundaries; coupons (valid / invalid); checkout while signed out; sign-in and registration validation; 404 page; responsive layout.
- **Both:** API status codes and auth on key endpoints; 6 screen sizes from 320 px to 1920 px; CI pipeline status (TaskFlow).

**Out of scope**
- Real payments (BevSupply uses Stripe Checkout; no card was entered).
- Load/performance and full security testing (only basic access-control and input checks).
- Firefox, Safari and real devices in this cycle (listed as gaps in the [compatibility matrix](compatibility-matrix.md)).

## 3. Approach
| Activity | How |
|---|---|
| Scripted functional tests | 37 test cases written first (ID, steps, expected result), then run with Playwright scripts that take a screenshot at each check |
| Negative and boundary tests | Empty and invalid inputs; dates in the wrong order; negative numbers; quantities 3 / 6 / 47 / 48 |
| Basic security checks | Protected URLs signed out; other company's workspace; `<img onerror>` in a project name; replaying a session cookie after sign-out; login and reset messages that don't reveal which e-mails exist |
| API checks | 11 requests with Python: expected status codes, validation errors, 401 without a token |
| Responsive checks | Key pages at 1920, 1366, 768 (tablet), Pixel 7, iPhone 13 size and 320 px: sideways scroll, broken images, JavaScript errors |
| Exploratory | Following up anything odd: e.g. tracing the sign-in error to the API, and the CI failure to its log |
| Review | Results marked `CHECK` by a script were reviewed by hand before being set to Pass or Fail |

## 4. Test environment
- Live production sites (no separate test environment was available).
- Chromium 158 via Playwright 1.63, headless; phones and tablets emulated.
- Test data: one TaskFlow test account and workspace ("QA Test Workspace", `example.com` e-mail). On BevSupply, no account could be created because of BUG-01; the cart works without one.

## 5. Entry and exit criteria
- **Entry:** both sites reachable (HTTP 200); the plan and test cases written.
- **Exit:** every planned case run and given a status; every failure reported as a bug with steps and evidence; the gaps (browsers, devices) written down.

## 6. Severity model
| Severity | Meaning |
|---|---|
| Critical | A core flow is impossible for all users (sign-in, ordering, data loss) |
| High | A core flow gives wrong results (e.g. wrong price charged) or blocks many users |
| Medium | A feature is broken but there is a workaround, or the problem is in the development process (e.g. CI) |
| Low | Cosmetic or minor |

## 7. Risks
| Risk | Mitigation |
|---|---|
| Testing on production creates data | One clearly named test workspace; no orders or payments |
| Free hosting "sleeps" (Render) | First API request allowed up to 60 s; the result is checked again |
| Only one browser engine | Stated on every result; Firefox/WebKit planned as the next step |

## 8. Results (summary)
- TaskFlow: 19/19 UI cases passed; API 3/3 passed; CI failing (BUG-03, Medium).
- BevSupply: 12/18 UI cases passed; API 4/8 passed. Bugs: BUG-01 sign-in and API database errors (Critical), BUG-02 bulk price not charged (High), BUG-04 broken product photos (Low), BUG-05 4 px sideways scroll (Low).
- Release advice: **BevSupply should not take orders until BUG-01 and BUG-02 are fixed and retested.** TaskFlow works for users, but its CI should be fixed so that regressions are caught again.
