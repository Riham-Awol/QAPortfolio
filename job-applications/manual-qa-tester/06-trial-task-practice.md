# Paid Trial Task (4–6 hours) — Practice Guide

The trial shows *how* you test, not only *how many* bugs you find. Practise once with the simulated brief below before the real one.

## Simulated assignment (practice brief)

> **Demonstration exercise — not real client work.**
> **Client brief:** "We're releasing the sign-up and booking flow of our salon booking site next week. Please test the sign-up, sign-in and booking of an appointment on desktop and mobile. Deliver test cases, bug reports and a short summary. Time: 5 hours."
> **Practice target:** your own **Yora Beauty** live site (https://beautylux.onrender.com/) — test only with your own test accounts. Or use the public practice site https://www.saucedemo.com/.

## Suggested 5-hour plan
| Time | Activity | Output |
|---|---|---|
| 0:00–0:20 | Read the brief twice; list scope, out-of-scope items and deliverables; send questions in one message | Scope notes + questions |
| 0:20–0:50 | Explore the product; list features and risks (forms, payments, roles, mobile) | Risk list |
| 0:50–1:15 | One-page test plan: scope, environments, approach, time plan | `test-plan.md` |
| 1:15–2:00 | Test scenarios and 15–25 test cases (positive, negative, boundary, UI) | Test case sheet |
| 2:00–3:30 | Execute on Chrome desktop, then a phone (real or DevTools), then Firefox or Edge; exploratory session (refresh, double click, back button) | Results + evidence |
| 3:30–4:15 | Write bug reports; reproduce each twice; screenshots or short recordings | Bug reports |
| 4:15–4:35 | Regression: re-run the smoke cases once more | Updated results |
| 4:35–5:00 | Summary report; re-read everything; submit | Final package |

## Practice scenarios for the simulated brief
| ID | Scenario | Type |
|---|---|---|
| SU-01 | Sign up as a customer with valid data | Positive |
| SU-02 | Sign up with a phone number already registered | Negative |
| SU-03 | Password with 5 characters (rule says 6+) | Boundary |
| SU-04 | Password with exactly 6 characters | Boundary |
| SU-05 | Passwords don't match | Validation |
| SU-06 | Submit without accepting the Terms | Validation |
| SU-07 | Phone number with letters / wrong length | Validation |
| SI-01 | Sign in with valid / wrong password / unknown number | Positive / negative |
| BK-01 | Book an available slot | Positive |
| BK-02 | Book a slot in the past / already taken | Negative |
| BK-03 | Double-click "Book" | Exploratory |
| UI-01 | Every step at 360 px wide with no horizontal scroll | Responsive |
| BR-01 | Repeat SU-01 and BK-01 in Firefox or Edge | Compatibility |

## Recording evidence
- Screenshot every failure: the whole window, with the URL visible when possible. Crop out personal data.
- For anything with timing (double clicks, loading), record a short video (OBS, the Windows Game Bar or ShareX).
- Note the browser and version (`chrome://version`), OS and screen size for each bug.
- Keep a timestamped notes file while testing; it makes writing reports fast.

## Bug report template
```
Title: <what is wrong> on <page> when <action>
Environment: <OS>, <browser + version>, <device / viewport>, <URL/build>
Preconditions: <account, data>
Steps: 1. … 2. … 3. …
Expected: <what should happen> (source: brief / common practice)
Actual: <what happens>
Severity: Critical / High / Medium / Low      Priority (suggested): P1–P4
Reproducibility: e.g. 3/3
Evidence: <screenshot / video / console error>
```

## Final submission checklist
- [ ] Test plan (1 page)
- [ ] Test cases with Pass/Fail for each, and a bug ID linked to each failure
- [ ] Bug reports: one per bug, reproduced at least twice, evidence attached, severity justified, no duplicates
- [ ] Browser/device list: what was tested where (real vs emulated)
- [ ] Regression/smoke result at the end
- [ ] Summary: counts, top 3 risks, **what was not tested and why**, time spent
- [ ] Files named consistently; spelling checked; delivered in the requested format **before** the deadline
- [ ] Short delivery message (template below)

> Hi <name>, the trial task is complete. **Scope:** sign-up, sign-in and booking on Chrome (desktop), <phone>, and Firefox. **Results:** <N> test cases, <P> passed, <F> failed; <B> bugs (<x> high). **Most important:** <one line>. **Not covered:** <items + reason>. Time spent: <h> h. Happy to clarify anything.

## Common ways to lose points (avoid them)
Vague steps ("go to the page") · several bugs in one report · "works correctly" as an expected result · no evidence · claiming you tested on a device you didn't · going over time without telling the client.
