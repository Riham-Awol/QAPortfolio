# Missing Evidence and Next Steps

## Not found during the review (please provide or confirm)
| Item | Status | What to do |
|---|---|---|
| **qa-automation-learning** (Java, Selenium, Cucumber, Maven, SauceDemo) | Not in your GitHub account or this session; GitHub search found no repo of yours with that name | Push it to GitHub, re-run it, and send the link. Until then the portfolio lists Java/Cucumber as "learning" and shows no results |
| **Digital lending application QA** (loans, approvals, repayments, maker/checker, digital signatures) | No documents, bug reports or screenshots found in any repository I could access (`myfinance` is empty) | Share sanitized test cases/bug reports **if your agreement allows it**. Until then the portfolio shows an "evidence to be added" placeholder and the CV doesn't mention it |
| **"2 years of QA experience"** | Your CV shows ~2 years in software (internship Jun 2024 → freelance → 2026), with the dedicated QA phase on 5C from April 2026 | The portfolio says "about two years of hands-on experience building and testing web applications". Keep that wording; it's accurate |
| Real-device testing (phone / tablet) | All mobile results are emulation | Record a 2–3 minute video of you testing 5C or Yora on your own phone; add it to the evidence gallery |
| Screen recordings | None found | One short bug-reproduction video adds a lot (the posting asks for reels/recordings) |
| Yora Beauty test results | 61 Playwright tests exist, but no recorded run | Run `npm run test:e2e` once and save the report/screenshot |
| Education wording | Your developer CV says "University of Technology and Innovation, expected Sept 2026"; your certificate says HiLCoE, graduated 16 March 2026 | The QA CV uses the certificate. Update the developer CV so they match |
| Tester name in 5C run records | Workbook runs record "Tester: not recorded" | Set `WORKBOOK_TESTER` in future runs so your name appears in the evidence |

## About AI assistance (be ready for this)
Many of the 5C test files and reports were written on branches created with Claude (branch names such as `claude/...` are visible in the run records). The portfolio says you use Claude as an assistant and review the results. Make sure you can explain any test or bug on this site in your own words. The CTO may pick one at random.

## Before you apply — in order
1. Read every page of the portfolio and the work samples; reproduce 2–3 of the bugs yourself so you can explain them.
2. Make **QAPortfolio** public (or host it on GitHub Pages / Vercel) and merge the branch `claude/beautiful-gauss-mexcqm` into `main`.
3. Add qa-automation-learning (or remove the mention).
4. Turn on 2FA everywhere (see 08-contractor-readiness-checklist.md).
5. Record one phone-testing video.
6. Practise the AI interview answers out loud (05), and do the trial-task practice once (06).
7. Apply before **13 February 2027** with: portfolio link, CV PDF, work sample PDF.
