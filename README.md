# Riham Awol — QA Engineer Portfolio

Junior QA Engineer · manual testing · test cases · bug reports · browser & device testing · regression · Playwright / Selenium / Postman

**Open `index.html`** (or the hosted site) to see the portfolio: projects, test cases with real results, bug reports with before/after screenshots, a cross-browser matrix and an evidence gallery.

## Highlights (all from real, dated test runs)
- **5C Mentorship** (live: https://www.5c-mentorship.com/): post-development QA. 43-case end-to-end workbook run before and after fixes; **282 defects logged, 281 closed after retest**.
- **Nightly regression, 14 Dec 2026:** browser suite passed in **Chromium (74), Firefox (53) and WebKit (53)**; Postman/Newman **29/29 assertions**; API 164 passed; unit 168 passed.
- **Browser-specific bug:** Safari's engine (WebKit) failed on every page load because of an unsupported push-notification library (DEF-035-01); fixed and retested.
- **Mobile bugs:** the header pushed the logout menu off-screen on phones under 410 px; dialogs were covered by the top bar. Fixed and retested at 412/375/360/320 px.

## Repository map
```
index.html                         Portfolio website (static: HTML + CSS + JS, no build)
assets/evidence/                   Real screenshots: bugs (before/after), cross-browser, mobile, Selenium, live sites
assets/docs/                       CV and QA work sample report (PDF)
job-applications/manual-qa-tester/ CV, intro, work samples, interview and trial-task prep, contractor checklist
```

## View locally
```bash
npx http-server . -p 8080    # then open http://localhost:8080
```
No build step: you can also open `index.html` directly.

## About the evidence
Every screenshot comes from a real test run or the live site, and each result shows its date. The source repository for 5C is private, so the relevant evidence is copied here. I use Claude as an assistant for automation code and documentation; I review every result I publish.
