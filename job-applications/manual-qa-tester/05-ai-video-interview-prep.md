# AI Video Interview — Preparation

**How to use this:** read each answer, then say it out loud **in your own words**. Don't memorise it. Aim for 45–75 seconds per answer. Every example below is from your real work, so you can talk about it confidently.

**Setup checklist:** quiet room · light in front of you, not behind · camera at eye level · stable internet (have a mobile hotspot ready) · one practice recording watched back before the real one.

---

### 1. Tell me about yourself
**Answer:** "I'm Riham, a junior QA engineer from Addis Ababa. I studied Computer Science at HiLCoE and started out as a web developer, and over the last couple of years I've moved more and more into testing. My main QA project is 5C Mentorship, a live mentorship platform with payments. I wrote the test cases, tested every main journey before and after fixes, and logged and retested a few hundred defects. I also set up a nightly regression run in Chrome, Firefox and Safari's engine. What I enjoy most is taking a vague 'it's broken' and turning it into exact steps a developer can fix."
**Short version:** "Junior QA engineer, CS graduate, development background. My main QA work is on 5C Mentorship: test cases, bug reports, retesting and cross-browser regression."

### 2. Why do you want to work as a Manual QA Tester?
**Answer:** "Because the part of software work I like most is finding out what really happens when a real person uses the product. When I tested 5C on a small phone, I found the logout menu was pushed off the screen. No unit test would have caught that, but a user would hit it on day one. I also like task-based work: a clear scope, a deadline and a finished report."
**Short version:** "I like finding what real users would hit, and I like work with clear scope and a finished deliverable."

### 3. How do you write test cases?
**Answer:** "I start from the requirement and list what the user should be able to do. Then for each feature I write a positive case, negative cases and edge cases. For 5C sign-up: a valid sign-up, an e-mail that already exists, a password that's too short, passwords that don't match. Each case has preconditions, numbered steps, test data and an expected result you can actually check, like 'stays on /signup and shows an error', never 'works correctly'."
**Short version:** "From the requirement: positive, negative and boundary cases, each with steps, data and a checkable expected result."

### 4. How do you reproduce a bug?
**Answer:** "First I write down exactly what I did and what I saw. Then I go back to a clean state, like a fresh browser or a new test account, and repeat the steps. Then I cut it down to the fewest steps that still cause it. On 5C, a checkout locked up only when the user closed the PayPal tab instead of cancelling. Finding that exact action was what made it fixable. I also note how often it happens, like 5 out of 5, and in which browser."
**Short version:** "Clean state, repeat, reduce to the minimum steps, note frequency and environment."

### 5. What information belongs in a bug report?
**Answer:** "A clear title, the environment and browser or device, preconditions, numbered steps, the expected result and why, the actual result, severity and priority, and evidence: a screenshot or recording and any error message. One bug per report. My test is: can the developer reproduce it without asking me anything?"
**Short version:** "Title, environment, steps, expected vs actual, severity, priority, evidence. One bug per report, reproducible without questions."

### 6. How do you decide severity and priority?
**Answer:** "Severity is the impact on the user, and I set that. Priority is how soon it should be fixed, and that's the product owner's call, though I suggest one. At 5C, a mentee who paid but couldn't open the course was critical: money and a core feature. A colour inconsistency was low. Sometimes they differ: a typo on the home page is low severity, but it might be high priority before a launch."
**Short version:** "Severity is impact, set by me. Priority is urgency, decided by the product owner. Example: paid user locked out = critical."

### 7. What is regression testing?
**Answer:** "Checking that things that used to work still work after a change. After a fix I first retest the bug itself, then the related areas. At 5C, after fixing interrupted payments I re-ran registration, payments, duplicate-payment and withdrawal cases. The stable checks we automated, so they run every night."
**Short version:** "Making sure a change didn't break what worked: retest the fix, then related areas, and automate the stable checks."

### 8. How do you test a website across different browsers?
**Answer:** "I pick the browsers the users actually have: Chrome, Safari, Firefox and Edge, plus phones. I run the main journeys in each and compare. On 5C, the same journey passed in Chrome but failed immediately in Safari's engine, because a notification library threw an error there on every page load. I also check layouts at phone and tablet widths, and I always label whether a result is from a real device or from emulation."
**Short version:** "Main journeys in Chrome, Safari, Firefox and Edge, plus phone and tablet widths. Example: a Safari-only error on 5C."

### 9. How would you test a login page?
**Answer:** "Positive: a valid login for each role and landing on the right page. Negative: wrong password, unknown e-mail, empty fields, invalid e-mail format. The error message shouldn't reveal which one was wrong. Then security and session: password masked, a protected page redirects when logged out, logout really ends the session, the Back button after logout, lockout after several failed attempts. Then UI: mobile layout, keyboard Enter submits, and it works in different browsers."
**Short version:** "Valid per role; wrong password, unknown user, empty, bad format; generic errors; session and logout; lockout; mobile and browsers."

### 10. What would you do if you couldn't reproduce a reported bug?
**Answer:** "I wouldn't close it straight away. I'd ask for the exact environment, account and time, and compare with mine: browser, device, data, network. I'd try variations like a slow network, a double click or refreshing in the middle. At 5C, a 'random' error turned out to happen only when the server's answer was lost. If I still can't reproduce it, I write down what I tried and keep it open as 'needs more information'."
**Short version:** "Get exact details, match the environment, try variations, document what I tried, don't just close it."

### 11. How do you communicate issues to developers?
**Answer:** "Factually and kindly. The report speaks for itself, with steps, evidence and no blame. For something critical I message them right away rather than waiting for the final report. Because I've worked as a developer, I sometimes add where I think the cause is, but I keep that as a note, not an instruction."
**Short version:** "Clear evidence, no blame, critical issues flagged immediately."

### 12. How do you organise independent, task-based work?
**Answer:** "I read the brief, list the scope and ask my questions in one message early. Then I time-box: planning, test cases, execution, bug reports and the summary. I send short progress updates if the task is longer than a day. I finish with a checklist: every bug reproduced twice, evidence attached, and what I didn't test and why."
**Short version:** "Clarify scope early, time-box, update, finish with a quality checklist."

### 13. What automation experience do you have?
**Answer:** "Mostly Playwright. On 5C there's a browser regression suite that runs every night in Chrome, Firefox and Safari's engine. I've also used Selenium in Python as a second check, Postman with Newman for the API, and k6 for basic load tests. I'm currently learning Java with Selenium and Cucumber. I use an AI assistant to speed up writing test code, but I decide what to test and I check every result."
**Short version:** "Playwright mainly; Selenium in Python, Postman/Newman, k6; learning Java + Cucumber."

### 14. How do you handle a task with unclear requirements?
**Answer:** "I write down what I think the expected behaviour is and ask the client to confirm, so it's quick for them to answer. If I can't wait, I test with clearly stated assumptions and flag them in my report. On 5C, some questions, like which browsers to officially support, were business decisions, so I logged them as open decisions instead of guessing."
**Short version:** "Ask specific questions early, state assumptions in writing, flag business decisions instead of guessing."
