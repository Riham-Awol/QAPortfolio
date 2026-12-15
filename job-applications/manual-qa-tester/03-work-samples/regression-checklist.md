# Regression Testing — Checklist and Plan

## A. Reusable regression checklist (web app release)
> A template I apply to any web project. The items come from the TaskFlow and BevSupply test cases (IDs in brackets).

**Build:** ______ **Environment:** ______ **Browser/device:** ______ **Tester:** Riham  **Date:** ______

**1. Smoke (stop and report the build as blocked if any of these fail)**
- [ ] Home / landing page loads with no console errors (T-01, E-01)
- [ ] Sign-up and log-in work; wrong password shows a clear message (T-03, T-08, E-10)
- [ ] Main journey works: create project → task (TaskFlow); product → cart → checkout page (BevSupply)
- [ ] Sign-out ends the session (T-18, T-19)
- [ ] API health **and** one database-backed endpoint respond (API-01/02, API-09)

**2. Retest fixed bugs**
- [ ] Each bug fixed in this build: follow its original steps; attach "after" evidence; close or reopen

**3. Related areas (what the change touched)**
- [ ] The changed feature's positive, negative and boundary cases
- [ ] Features sharing the same data (e.g. a price change → product page, cart, coupon, tax, checkout total)
- [ ] Permissions: signed-out access, other company's data, wrong role (T-04, T-13)

**4. Cross-cutting**
- [ ] Refresh / Back button mid-flow; cart survives a reload (E-07)
- [ ] Phone (320–412 px) and tablet layout; no sideways scroll; no broken images
- [ ] Chrome + one other engine (Firefox or Safari/WebKit)
- [ ] API checks pass; CI pipeline is green

**5. Report**
- [ ] Pass/fail per section, new bugs with IDs, what was not tested and why

## B. Regression plan for the open bugs (15 Dec 2026 cycle)
| When this is fixed | Retest | Then re-run (related cases) |
|---|---|---|
| **BUG-01** sign-in / API 500 | E-10, API-02, 03, 04, 08 | Registration, sign-in → dashboard, checkout while signed in, product list from the API (not the fallback), coupons through the API |
| **BUG-02** bulk tier not charged | E-14, E-18 (47 / 48 / 239 / 240 units) | E-06 totals, E-15 minimum quantity, E-17 coupon on a tier price, tax and delivery on the new subtotal, checkout amount sent to Stripe |
| **BUG-03** CI key length | CI run: 165/165 tests | The E2E smoke and Docker jobs must now run and pass; read their logs, since they have not run since 10 Dec |
| **BUG-04** broken photos | Isotonic Sports Blue, Sparkling Grape pages | Home, product list, search results; image alt text |
| **BUG-05** 4 px overflow | E-13 at 390 px | 320 px and tablet; other pages using the same card style |

## C. How the regression run is done
The 15 Dec scripts in [`qa-runs/2026-12-15/scripts`](../../../qa-runs/2026-12-15/scripts/) re-run the whole cycle in a few minutes. After a fix, I re-run them, compare `results.json` with the previous run, and check by hand any case that changed status.
