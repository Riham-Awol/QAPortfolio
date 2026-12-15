# Regression Testing — Checklist and Real Examples

## A. Reusable regression checklist (web app release)
> Reusable template I apply to any web project; the items come from my 5C regression runs.

**Build:** ______ **Environment:** ______ **Browser/device:** ______ **Tester:** ______ **Date:** ______

**1. Smoke (stop and report the build as blocked if any of these fail)**
- [ ] App loads with no console errors
- [ ] Sign-up → verification e-mail → login
- [ ] Main journey: find item/program → pay (sandbox) → confirmation
- [ ] Logout ends the session

**2. Retest fixed bugs**
- [ ] Each bug fixed in this build: follow its original steps; attach "after" evidence; close or reopen

**3. Related modules (areas the changes touched)**
- [ ] Changed module's positive, negative and boundary cases
- [ ] Modules sharing the same data (e.g. payment change → enrollment, invoices, wallet, refunds)
- [ ] Permissions for each role on the changed pages/APIs (403 for the wrong role)

**4. Cross-cutting**
- [ ] Refresh / Back button mid-flow; double-click submit
- [ ] Phone (360–412 px) and tablet layout; no horizontal scroll; dialogs not covered
- [ ] Chrome + one other engine (Firefox or Safari/WebKit)
- [ ] API collection (Postman/Newman) passes

**5. Report**
- [ ] Pass/fail per section, new bugs with IDs, what was not tested and why

## B. Real examples from 5C Mentorship
| Example | What happened |
|---|---|
| **Retesting after a fix** | DEF-034-03 (header cut off at 320 px): retested on 412/375/360/320 px phones after the fix; the profile menu was reachable and the case passed. Before/after screenshots: `assets/evidence/5c/bugs/` |
| **Testing related modules** | After the E2E-033 fixes (interrupted workflows), I re-ran E2E-001, 005, 007, 010, 012 and 020 (registration, payment, duplicate payment, time zones, reviews, withdrawals) with all tools; all passed |
| **Full regression, first pass** | REG-001: 32 of 38 cases passed; 5 failures were all in the tests or test data, not new product faults; fixed and re-run → 37/38 (the remaining failure was waiting on an owner decision) |
| **Regression on a new build** | REG-002: 34/38, then 36/38 on newer builds (again test/data issues), then **38/38** on `681186d` |
| **Automated regression in CI** | REG-003: the nightly pipeline had failed on every run since September (setup error). I found the root cause, fixed the pipeline, and it now passes every step; latest green run 14 Dec 2026 |
