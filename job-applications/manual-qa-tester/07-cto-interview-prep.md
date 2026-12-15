# CTO Interview (30 minutes) — Technical Preparation

Expect: a walk-through of your portfolio (have the 5C bug reports and the nightly run ready), a few fundamentals, and one or two "what would you do" scenarios. Answer at a junior level: clear and practical, with real examples.

## 1. Manual testing fundamentals
- **Verification vs validation:** are we building it right (meets the spec)? vs are we building the right thing (meets the user's need)?
- **Functional vs non-functional:** what it does vs how well it does it (performance, usability, security, compatibility).
- **Black-box testing:** I test through the UI/API without depending on the code. My development background helps me guess where bugs hide (white-box thinking).

## 2. SDLC and STLC
- **SDLC:** requirements → design → development → testing → deployment → maintenance. I've worked across it as an intern and freelancer.
- **STLC:** requirement analysis → test planning → test case design → environment setup → test execution → test closure (report, lessons learned).
- **Where QA fits best:** early. Reviewing requirements and asking questions catches bugs before they're coded.

## 3. Test case design
**Equivalence partitioning:** group inputs that should behave the same and test one from each group.
*Example (5C sign-up password):* valid (≥ minimum length) · too short · empty · mismatch with confirmation.

**Boundary value analysis:** test at, just below and just above each limit.
*Example (Yora password "6+ characters"):* 5 ✗, 6 ✓, 7 ✓. *Example (PaySure amount):* `1500.00` ✓, `1500.001` → found a crash.

**Decision tables / state transitions:** e.g. a subscription: unpaid → paid → refunded; can a refunded user still open content?

**Error guessing / exploratory testing:** double click, refresh mid-payment, Back button, lost network. This is how I found the 5C double-withdrawal and checkout-lock bugs.

## 4. Severity vs priority
| | High priority | Low priority |
|---|---|---|
| **High severity** | Paid users can't open content (5C BUG-003) | Crash in a rarely used admin export |
| **Low severity** | Company name misspelled on the home page before launch | Slightly misaligned icon in settings |

## 5. Bug life cycle
New → Assigned → In progress → Fixed → **Retest (QA)** → Closed, or Reopened if it still fails. Side states: Duplicate, Rejected/Not a bug, Deferred, Need more info.
*5C example:* 282 workbook defects; 281 closed after retest; 1 marked "fixed, verified by code review only", because I'd rather label that honestly than call it retested.

## 6. Regression vs retesting
- **Retesting:** run the failed case again to confirm *this* bug is fixed.
- **Regression:** check that the fix (or any change) didn't break *other* things.
*Example:* after the E2E-033 fixes I retested E2E-033, then ran the regression on registration, payments, duplicate payments, time zones, reviews and withdrawals.

## 7. Smoke vs sanity
- **Smoke:** a quick, broad check that a new build is testable (app loads, login works, main flow works). If it fails, the build is rejected.
- **Sanity:** a quick, narrow check of one area after a small change or fix.

## 8. Browser compatibility
- Choose browsers from analytics or the client's audience; cover the engines: Chromium (Chrome/Edge), Gecko (Firefox), WebKit (Safari).
- Check layout, forms, input types (date pickers differ), fonts, storage/cookies, and APIs the browser may not support.
- *Real example:* 5C passed in Chromium but failed in WebKit because a push-notification library threw an error on every page load (DEF-035-01).
- Emulation (DevTools, Playwright devices) is good for coverage, but always confirm the key flows on a real phone.

## 9. API testing fundamentals
- **Methods:** GET read · POST create · PUT/PATCH update · DELETE remove.
- **Status codes:** 200 OK · 201 Created · 400 Bad request · 401 Not logged in · 403 Logged in but not allowed · 404 Not found · 409 Conflict · 500 Server error.
- **What to check:** status code, response body and schema, error messages, auth (token missing/expired), permissions per role, response time.
- *Real example (5C Postman):* invalid login → 400 with `error`; profile without a token → 401; mentee creating a program → 403.

## 10. Automation fundamentals
- **What to automate:** stable, repeated, high-value checks (login, payment, regression). **What not to:** one-off checks, UI that changes daily, judging what "looks right".
- **Page Object Model:** selectors and actions for a page live in one class, so tests stay readable and a UI change is fixed in one place.
- **Flaky tests:** use proper waits (no fixed sleeps), independent test data, and stable selectors (roles/labels).
- **CI:** tests run automatically on each push or each night (5C nightly on GitHub Actions).
- Be honest: "I'm strongest in Playwright; Java + Cucumber I'm still learning."

## 11. Test documentation
Test plan · test scenarios · test cases · bug reports · traceability (requirement → test → bug) · test summary report with a go/no-go recommendation and known limitations.

## 12. Communication with developers
Facts and evidence, no blame; one bug per report; reproduce before reporting; flag critical issues immediately; agree on severity definitions up front; say clearly what you did **not** test.

## Practice scenarios
1. **"We release in 2 hours. You have 1 hour. What do you test?"** → A smoke test of the critical paths (login, the main transaction, payment), the areas changed in this release, then the highest-risk browsers. Report what was skipped.
2. **"A developer says your bug is 'not a bug'."** → Point to the requirement or expected behaviour; if it's unclear, ask the product owner to decide; update the report with the decision.
3. **"Users say checkout sometimes fails."** → Collect details (browser, time, account), check the console and network, try a slow network, double clicks, Back/refresh and a closed payment tab. That's exactly how I found the 5C PayPal lock.
4. **"How would you test a file upload?"** → Valid types and sizes; boundary sizes (at, below and above the limit); wrong type with a renamed extension; empty file; very long file name; upload cancelled midway; malware handling (my PaySure project scans receipts with ClamAV and refuses the upload if the scanner is down); upload on a phone.

## Questions to ask the CTO (pick 2)
- What kinds of products and test tasks come up most often: web, mobile or games?
- Which bug tracker and test management tools do clients usually use?
- How is a task's deliverable reviewed and accepted?
- What separates a contractor you give repeat tasks to from one you don't?
