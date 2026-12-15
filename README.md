# Riham Awol — QA Engineer Portfolio

Junior QA Engineer · manual testing · test cases · bug reports · responsive testing · regression · API testing · Playwright

**Website:** https://riham-awol.github.io/QAPortfolio/ (GitHub Pages). You can also open `index.html` directly.

## Highlights (all from one real test cycle on live sites, 15 Dec 2026)
- **TaskFlow** (project & task management, https://shi-task-management-system.vercel.app): 19 UI test cases, **19/19 passed**. Covers registration, login, projects, tasks, Kanban/Table views, workspace isolation between companies, and session revocation after sign-out.
- **BevSupply** (B2B e-commerce, https://e-commerce-frontend-eta-lac.vercel.app): 18 UI test cases, **12/18 passed**. Covers search, filters, cart totals, bulk-price tiers, coupons, checkout access and forms.
- **BrandAI** (AI marketing platform, https://brandai-app.vercel.app, repo `BrandAI`): 5 live smoke checks, **5/5 passed**. I also reviewed its CI run of 14 Dec: unit 193/193, integration 150/150 and Playwright E2E 47 passed, but the Docker step fails.
- **CineVault** (movie & TV discovery, https://cinevault-sigma-gold.vercel.app, repo `Rue`): 7 cases, **6/7 passed**. Covers search, details, trailer modal, protected watchlist and login errors.
- **Her Solution** (GBV support app, https://hersolution.vercel.app, repo `BruhEnat`): 6 safety-feature checks, **6/6 passed**: calculator disguise, PIN unlock and quick exit. Tested read-only: no reports were submitted, and SOS and the silent alarm were not triggered.
- **11 API checks** across both back ends, 7 passed. **6 screen sizes** per app, from a 320 px phone to a 1920 px desktop.
- **7 bugs reported** with steps and screenshots or CI logs:
  - **Critical:** no one can sign in to BevSupply, because every database call on its API returns HTTP 500.
  - **High:** bulk-tier prices are shown but never charged.
  - **Medium (×2):** TaskFlow's CI has been red since 10 Dec because of a wrong-length test key, and BrandAI's CI Docker build fails on a missing `public/` folder.
  - **Low (×3):** broken product photos, a 4 px sideways scroll, and an intermittent React hydration error on CineVault.

## Repository map
```
index.html                         Portfolio website (static: HTML + CSS + JS, no build)
assets/evidence/                   Screenshots taken by the test scripts (taskflow/, bevsupply/, brandai/, cinevault/, hersolution/, live/)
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
