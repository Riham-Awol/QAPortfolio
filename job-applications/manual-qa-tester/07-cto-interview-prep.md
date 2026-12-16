# CTO Interview (30 minutes) — Technical Preparation

Expect: a walk-through of your portfolio (have the TaskFlow/BevSupply bug reports and the test scripts ready), a few fundamentals, and one or two "what would you do" scenarios. Answer at a junior level: clear and practical, with real examples.

## 1. Manual testing fundamentals
- **Verification vs validation:** are we building it right (meets the spec)? vs are we building the right thing (meets the user's need)?
- **Functional vs non-functional:** what it does vs how well it does it (performance, usability, security, compatibility).
- **Black-box testing:** I test through the UI/API without depending on the code. My development background helps me guess where bugs hide (white-box thinking).

## 2. SDLC and STLC
- **SDLC:** requirements → design → development → testing → deployment → maintenance. I've worked across it as a frontend developer (Tofi Technologies), as an intern (WeTech PLC) and on web applications I built and tested myself.
- **STLC:** requirement analysis → test planning → test case design → environment setup → test execution → test closure (report, lessons learned).
- **Where QA fits best:** early. Reviewing requirements and asking questions catches bugs before they're coded.

## 3. Test case design
**Equivalence partitioning:** group inputs that should behave the same and test one from each group.
*Example (TaskFlow registration password):* valid (8+ characters) · too short (`abc` → "Password must be at least 8 characters") · empty.

**Boundary value analysis:** test just below, on and just above each limit.
*Example (BevSupply bulk tier at 48 units):* 47 → $0.50 each, 48 → should be $0.48 each. Testing exactly 47 and 48 found BUG-02: the tier was never applied.

**Boundary value analysis:** test at, just below and just above each limit.
*Example (Yora password "6+ characters"):* 5 ✗, 6 ✓, 7 ✓. *Example (PaySure amount):* `1500.00` ✓, `1500.001` → found a crash.

**Decision tables / state transitions:** e.g. a subscription: unpaid → paid → refunded; can a refunded user still open content?

**Error guessing / exploratory testing:** double click, refresh mid-payment, Back button, lost network. This is how I traced BevSupply's sign-in error: I sent the same requests straight to the API and saw that only the calls that reach the database fail (BUG-01).

## 4. Severity vs priority
| | High priority | Low priority |
|---|---|---|
| **High severity** | Nobody can sign in, so no orders (BevSupply BUG-01) | Crash in a rarely used admin export |
| **Low severity** | Company name misspelled on the home page before launch | Slightly misaligned icon in settings |

## 5. Bug life cycle
New → Assigned → In progress → Fixed → **Retest (QA)** → Closed, or Reopened if it still fails. Side states: Duplicate, Rejected/Not a bug, Deferred, Need more info.
*My example:* the seven bugs from the 15 Dec cycle are "New / reported". Each gets retested with its original steps before I mark it closed, and I'd label anything only checked in the code as "verified by code review", not "retested".

## 6. Regression vs retesting
- **Retesting:** run the failed case again to confirm *this* bug is fixed.
- **Regression:** check that the fix (or any change) didn't break *other* things.
*Example:* when BevSupply's pricing bug is fixed I'll retest 47/48/239/240 units (retest), then cart totals, coupons, tax and checkout, which use the same subtotal (regression).

## 7. Smoke vs sanity
- **Smoke:** a quick, broad check that a new build is testable (app loads, login works, main flow works). If it fails, the build is rejected.
- **Sanity:** a quick, narrow check of one area after a small change or fix.

## 8. Browser compatibility
- Choose browsers from analytics or the client's audience; cover the engines: Chromium (Chrome/Edge), Gecko (Firefox), WebKit (Safari).
- Check layout, forms, input types (date pickers differ), fonts, storage/cookies, and APIs the browser may not support.
- *Real example:* BevSupply's home page scrolled 4 px sideways in a 390 px desktop window but not in emulated phones, so I recorded exactly which setup shows it (BUG-05). My last cycle was Chromium-only, and I say so: Firefox and WebKit are next.
- Emulation (DevTools, Playwright devices) is good for coverage, but always confirm the key flows on a real phone.

## 9. API testing fundamentals
- **Methods:** GET read · POST create · PUT/PATCH update · DELETE remove.
- **Status codes:** 200 OK · 201 Created · 400 Bad request · 401 Not logged in · 403 Logged in but not allowed · 404 Not found · 409 Conflict · 500 Server error.
- **What to check:** status code, response body and schema, error messages, auth (token missing/expired), permissions per role, response time.
- *Real example (BevSupply API):* invalid e-mail → 400 "Validation failed" ✔; `/api/auth/me` without a token → 401 ✔; wrong password → **500** instead of 401 ✘ (BUG-01); `/api/health` says OK even though the database is down, so the health check itself needs improving.

## 10. Automation fundamentals
- **What to automate:** stable, repeated, high-value checks (login, payment, regression). **What not to:** one-off checks, UI that changes daily, judging what "looks right".
- **Page Object Model:** selectors and actions for a page live in one class, so tests stay readable and a UI change is fixed in one place.
- **Flaky tests:** use proper waits (no fixed sleeps), independent test data, and stable selectors (roles/labels).
- **CI:** tests run automatically on each push or each night (TaskFlow runs 165 tests on every push. When I checked, it had been red since 10 Dec because of a wrong-length test key, so its E2E job wasn't running: BUG-03).
- Be honest: "I'm strongest in Playwright; Java + Cucumber I'm still learning."

## 11. Test documentation
Test plan · test scenarios · test cases · bug reports · traceability (requirement → test → bug) · test summary report with a go/no-go recommendation and known limitations.

## 12. Communication with developers
Facts and evidence, no blame; one bug per report; reproduce before reporting; flag critical issues immediately; agree on severity definitions up front; say clearly what you did **not** test.

## Practice scenarios
1. **"We release in 2 hours. You have 1 hour. What do you test?"** → A smoke test of the critical paths (login, the main transaction, payment), the areas changed in this release, then the highest-risk browsers. Report what was skipped.
2. **"A developer says your bug is 'not a bug'."** → Point to the requirement or expected behaviour; if it's unclear, ask the product owner to decide; update the report with the decision.
3. **"Users say checkout sometimes fails."** → Collect details (browser, time, account), check the console and network, try a slow network, double clicks, Back/refresh and a closed payment tab. On BevSupply I'd also check the API directly: in my last cycle, that is how I showed the sign-in failure came from the database layer and not the page.
4. **"How would you test a file upload?"** → Valid types and sizes; boundary sizes (at, below and above the limit); wrong type with a renamed extension; empty file; very long file name; upload cancelled midway; malware handling (my PaySure project scans receipts with ClamAV and refuses the upload if the scanner is down); upload on a phone.

## Questions to ask the CTO (pick 2)
- What kinds of products and test tasks come up most often: web, mobile or games?
- Which bug tracker and test management tools do clients usually use?
- How is a task's deliverable reviewed and accepted?
- What separates a contractor you give repeat tasks to from one you don't?
