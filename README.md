# Riham Awol — QA Engineer Portfolio

Junior QA Engineer · manual testing · test cases · bug reports · responsive testing · regression · API testing · Playwright

**Website:** https://riham-awol.github.io/QAPortfolio/ (GitHub Pages). You can also open `index.html` directly.

## Highlights (all from one real test cycle on live sites, 15 Dec 2026)
- **TaskFlow** (project & task management, https://shi-task-management-system.vercel.app): 19 UI test cases, **19/19 passed**. Covers registration, login, projects, tasks, Kanban/Table views, workspace isolation between companies, and session revocation after sign-out.
- **BevSupply** (B2B e-commerce, https://e-commerce-frontend-eta-lac.vercel.app): 18 UI test cases, **12/18 passed**. Covers search, filters, cart totals, bulk-price tiers, coupons, checkout access and forms.
- **11 API checks** across both back ends, 7 passed. **6 screen sizes** per app, from a 320 px phone to a 1920 px desktop.
- **5 bugs reported** with steps and screenshots:
  - **Critical:** no one can sign in to BevSupply, because every database call on its API returns HTTP 500.
  - **High:** bulk-tier prices are shown but never charged.
  - **Medium:** TaskFlow's CI has been red since 10 Dec because of a wrong-length test key.
  - **Low (×2):** broken product photos, and a 4 px sideways scroll.

## Repository map
```
index.html                         Portfolio website (static: HTML + CSS + JS, no build)
assets/evidence/                   Screenshots taken by the test scripts (taskflow/, bevsupply/, live/)
assets/docs/                       CV and QA work sample report (PDF)
qa-runs/2026-12-15/                Test scripts (Playwright + Python) and raw JSON results
job-applications/manual-qa-tester/ CV, intro, work samples, interview and trial-task prep, contractor checklist
.github/workflows/pages.yml        Publishes the site to GitHub Pages on every push to main
```

## View locally
```bash
npx http-server . -p 8080    # then open http://localhost:8080
```

## About the evidence
Every screenshot was taken during the dated test run on the live production sites. None are mock-ups. Results say which browser was used: Chromium only, with phones emulated. Firefox, Safari and real devices are listed as not yet tested. I use Claude as an assistant for automation code and documentation, and I review every result I publish.
