# Test Cases — 5C Mentorship

> **Real historical work.** Test cases from the 5C Mentorship test plan (`tests/TEST-PLAN.md`) and test workbook (`tests/workbook/cases.json`).
> *Actual Result* comes from the **Nightly Regression run of 14 Dec 2026** (GitHub Actions run 49339890062, where TC/NAV/MOB/PRF ran in Chromium, Firefox and WebKit) or from the **workbook runs of Oct 2026** (E2E cases, run before and after fixes).

| Test Case ID | Module | Scenario | Type | Preconditions | Steps | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|---|---|
| TC-01 | Sign-up | Successful mentor sign-up | Positive | On /signup; new e-mail | 1. Select the Mentor tab<br>2. Enter name, unique e-mail, password `TestPassword123!` twice<br>3. Click **Join Community** | Account created; redirected to /login | Redirected to /login | Pass |
| TC-02 | Sign-up | Successful mentee sign-up (default tab) | Positive | On /signup; new e-mail | 1. Keep the default Mentee tab<br>2. Fill all fields with valid data<br>3. Click **Join Community** | Account created; redirected to /login | Redirected to /login | Pass |
| TC-03 | Sign-up | Sign-up with an e-mail that already exists | Negative | E-mail from TC-02 already registered | 1. Fill the form with the TC-02 e-mail<br>2. Click **Join Community** | Request refused; user stays on /signup with an error | Stayed on /signup, error shown | Pass |
| TC-04 | Sign-up | Password shorter than the minimum (`Ab1`) | Boundary / validation | On /signup | 1. Enter `Ab1` in Password and Confirm<br>2. Submit | Validation error; no account created | Validation error shown | Pass |
| TC-04b | Sign-up | Password and confirmation do not match | Validation | On /signup | 1. Password `TestPassword123!`<br>2. Confirm `DifferentPassword123!`<br>3. Submit | "Passwords must match" style error; stays on /signup | Error shown | Pass |
| TC-05 | Login | Mentee logs in with valid credentials | Positive | Seeded mentee account | 1. Open /login<br>2. Enter the mentee e-mail and password<br>3. Click **Enter Dashboard** | Redirect to /homepage; welcome text and the user's name visible | As expected | Pass |
| TC-05b | Login | Mentor logs in with valid credentials | Positive | Seeded mentor account | 1. Open /login<br>2. Enter the mentor e-mail and password<br>3. Click **Enter Dashboard** | Redirect to /homepage; mentor name visible | As expected | Pass |
| TC-06 | Login | Correct e-mail, wrong password | Negative | Seeded mentee account | 1. Enter the mentee e-mail<br>2. Enter `WrongPassword!99`<br>3. Click **Enter Dashboard** | Error banner; user not logged in | Error banner shown | Pass |
| TC-07 | Login | E-mail that is not registered | Negative | — | 1. Enter `ghost_nonexistent@example.com` and any password<br>2. Submit | Same generic error banner (does not reveal whether the e-mail exists) | Error banner shown | Pass |
| TC-08 | Login | Invalid e-mail format | Validation | On /login | 1. Type `not-an-email`<br>2. Leave the field | Field marked invalid before submit | Field invalid | Pass |
| NAV-05 | Routing | Protected page without logging in | Negative / security | Logged out | 1. Open /homepage directly | Redirected to the login page | Redirected | Pass |
| NAV-04 | Routing | Unknown URL | Negative | — | 1. Open a URL that does not exist | Redirected to /webhome (no blank page) | Redirected | Pass |
| MOB-02 | Responsive | Login page on iPhone 13, Pixel 5 and iPad Mini | UI / responsive | Device emulation | 1. Open /login at 390×844, 393×851 and 768×1024 | Whole form visible; no horizontal scroll | No horizontal scroll on all three | Pass |
| MOB-06 | Responsive | Touch targets on phones and tablet | UI / accessibility | Device emulation | 1. Measure buttons and links on key pages | Every touch target at least 44×44 px | All targets ≥ 44×44 px | Pass |
| PRF-03 | Profile | Edit profile with invalid data | Validation | Logged in | 1. Open Edit Profile<br>2. Clear a required field / enter invalid data<br>3. Save | Validation message; invalid data not saved | Validation shown | Pass |
| E2E-006 | Payments | Failed payment must not create an enrollment | Negative / integration | Mentee, paid program, PayPal sandbox | 1. Start checkout<br>2. Make the sandbox payment fail<br>3. Open My Programs and the admin billing view | No enrollment, no paid invoice; clear failure message; user can retry | As received: FAIL — no enrollment (correct) but stuck on "Processing", retry blocked. After fixes: PASS | Pass (retest) |
| E2E-007 | Payments | Duplicate payment prevention | Negative / boundary | Mentee, paid program | 1. Click Pay twice quickly / resubmit after reload<br>2. Check billing records | Exactly one charge and one enrollment | As received: FAIL — a second tab charged again. After fixes: PASS | Pass (retest) |
| E2E-033 | Workflow | Browser refresh and interrupted workflow | Exploratory / negative | Requests in flight | 1. Submit a withdrawal, cut the connection, resend<br>2. Leave checkout at PayPal and come back<br>3. Reload mid-registration | Each action recorded once; clear message when an answer is lost; checkout can be completed | As received: FAIL (5 defects). After fixes: PASS | Pass (retest) |
| E2E-034 | Mobile | Full mentee journey on phones (412, 375, 360, 320 px) | Responsive / E2E | Mobile emulation | 1. Sign up → verify → search → pay → session → message → review, by tapping only | Every step can be completed; nothing hidden or covered | As received: FAIL (7 defects). After fixes: PASS | Pass (retest) |
| E2E-035 | Cross-browser | Same critical path in several browsers | Compatibility | Separate test user per browser | 1. Run sign-up → pay → session → review in each browser<br>2. Compare the saved data | Same result and same saved data in every browser | Chromium, WebKit, Edge: PASS. Firefox: blocked in that run | Pass* |

\* E2E-035: Firefox was blocked in that workbook run by an agreed decision (#35); the Firefox regression suite has passed in the nightly pipeline since.

## Coverage by test type

| Type | Cases |
|---|---|
| Positive | TC-01, TC-02, TC-05, TC-05b |
| Negative | TC-03, TC-06, TC-07, NAV-04, NAV-05, E2E-006 |
| Boundary / validation | TC-04, TC-04b, TC-08, PRF-03, E2E-007 |
| UI / responsive | MOB-02, MOB-06, E2E-034 |
| Exploratory | E2E-033 |
| Compatibility | E2E-035 (+ the whole TC/NAV/MOB/PRF set ran in 3 browser engines) |
