# Bug Reports — 5C Mentorship

> **Real historical work.** Defects I found and retested during 5C Mentorship QA (sources: `deliverables/06_Bug_Resolution_Report.md`, `tests/workbook/results/E2E-033.md`, `E2E-034.md`, `DEFECTS.json`). Rewritten in the format I use for a new client. Screenshots are the original test evidence.

## DEF-034-03: Top bar is wider than phones under 410 px — profile menu (settings, logout) is cut off

| Field | Detail |
|---|---|
| Bug ID | DEF-034-03 |
| Project | 5C Mentorship (web app) |
| Environment | Workbook test stack (React + Node + MongoDB), build 3b5b6d0 + workbook fixes |
| Browser / device | Chromium, 320×568 phone emulation; also seen on Pixel 7 |
| Severity | High |
| Priority | P2 (suggested) |
| Status | Closed — fixed and retested |

**Preconditions:** Logged in as a mentee

**Steps to reproduce**

1. Open the app on a 320 px wide phone
2. Look at the top bar
3. Try to open the profile menu (settings / logout)

**Expected result:** Top bar fits the screen; profile menu reachable

**Actual result:** Icons overflow to the right; the profile menu is off-screen, so the user cannot reach settings or log out

**Evidence**

![Before the fix (320 px)](../../../assets/evidence/5c/bugs/DEF-034-03-before-320px-header-cut.png)  
*Before the fix (320 px)*
![After the fix — retest passed](../../../assets/evidence/5c/bugs/DEF-034-03-after-320px-profile-menu.png)  
*After the fix — retest passed*

---

## DEF-033-02: Leaving checkout at PayPal locks the program on a disabled "Already Subscribed" button — payment impossible

| Field | Detail |
|---|---|
| Bug ID | DEF-033-02 |
| Project | 5C Mentorship (web app) |
| Environment | Workbook test stack, PayPal sandbox |
| Browser / device | Chromium desktop 1280×900 |
| Severity | High |
| Priority | P1 (suggested) |
| Status | Closed — fixed and retested |

**Preconditions:** Mentee pairs up with a paid program

**Steps to reproduce**

1. Click Pay to open PayPal
2. Close the PayPal tab without paying
3. Return to the program page

**Expected result:** The user can finish the payment (e.g. a "Complete Payment" button)

**Actual result:** Button shows "Already Subscribed" and is disabled; nothing was paid and the user cannot pay

**Evidence**

![Before the fix](../../../assets/evidence/5c/bugs/E2E-033-before-checkout-after-leaving-paypal.png)  
*Before the fix*

---

## DEF-033-03: When the server's answer is lost, every form shows only "Unknown error"

| Field | Detail |
|---|---|
| Bug ID | DEF-033-03 |
| Project | 5C Mentorship (web app) |
| Environment | Workbook test stack; network cut with a UI probe |
| Browser / device | Chromium desktop 1280×900 |
| Severity | Medium |
| Priority | P3 (suggested) |
| Status | Closed — fixed and retested |

**Preconditions:** Any of six forms (registration, program, session, review, withdrawal, payment)

**Steps to reproduce**

1. Fill the registration form
2. Cut the connection after clicking Join Community
3. Read the message

**Expected result:** A message saying the request may not have been received and is safe to resend

**Actual result:** "Unknown error" — the user does not know whether the account exists

**Evidence**

![Before the fix](../../../assets/evidence/5c/bugs/E2E-033-before-registration-lost-answer.png)  
*Before the fix*

---

## BUG-003: Mentees blocked from paid course material right after a successful payment

| Field | Detail |
|---|---|
| Bug ID | BUG-003 |
| Project | 5C Mentorship (web app) |
| Environment | Local build, April 2026 |
| Browser / device | Chromium desktop |
| Severity | Critical |
| Priority | P1 |
| Status | Closed — fixed and verified |

**Preconditions:** New mentee with no feedback history; PAID program

**Steps to reproduce**

1. Subscribe and pay for a PAID program
2. Open the program
3. Open the Discussion / Assignment / Feedback tabs

**Expected result:** Paid content is accessible

**Actual result:** Tabs are locked; the access rule treated a new mentee with no feedback as "feedback overdue"

**Evidence:** confirmed in the code (`FrontEnd/src/pages/mentorProgram/MentorProgram.js`, access rule) and by retesting after the fix.

---

## Defect summary for the whole 5C QA phase

| Source | Defects | Result |
|---|---|---|
| First QA pass (Apr–May 2026) | 15 (3 Critical, 2 High, 3 Medium, 7 Low) | 15/15 resolved |
| Test workbook, 43 cases (Oct 2026) | 282 (59 Critical, 87 High, 86 Medium, 50 Low) | 281 closed after retest; 1 fixed but verified by code review only |
