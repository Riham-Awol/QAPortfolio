# QA Portfolio — _[Your Name]_

**Manual QA Tester (Junior)** · Test plans · Test cases · Bug reports · Browser and device testing · Regression · Playwright automation

[![E2E regression tests](https://github.com/Riham-Awol/QAPortfolio/actions/workflows/e2e.yml/badge.svg)](https://github.com/Riham-Awol/QAPortfolio/actions/workflows/e2e.yml)

This repository is my work sample: a complete test cycle on a real, open-source product. It covers planning, test design, execution on desktop and mobile, bug reporting, and automated regression tests that run on every push.

## Highlights

| | |
|---|---|
| **Product tested** | [TodoMVC — JavaScript ES6](https://github.com/tastejs/todomvc/tree/master/examples/javascript-es6), pinned to commit `ff43b02` |
| **Test cases** | [40 written and executed](projects/todomvc/test-cases.md), also as [CSV](projects/todomvc/test-cases.csv) for import into a test management tool |
| **Bugs found** | [8 reported](projects/todomvc/bug-reports/), including 1 critical (data loss) and 1 major (text shown incorrectly) |
| **Automation** | 39 Playwright tests × desktop and mobile; CI also runs Firefox, WebKit and iPhone emulation |
| **Release decision** | [Test summary report](projects/todomvc/test-summary-report.md) |

### Bug I'm proudest of — [BUG-001](projects/todomvc/bug-reports/BUG-001.md)
Typing `it'd rain` shows **`itɽ rain`**, and `Watch '80s movies` shows **`Watch ➀s movies`**. It only happens when an apostrophe is followed by 0–9 or a–f, and edited titles look correct until you change filter. I found it during an exploratory session on unusual input and narrowed it down to a missing `;` in the HTML-escaping code.

![BUG-001](projects/todomvc/evidence/BUG-001-b-displayed.png)

## Repository map

```
projects/todomvc/          The full test cycle
  test-plan.md             Scope, approach, environments, criteria, risks
  test-cases.md / .csv     40 test cases with results
  bug-reports/             8 bug reports + index
  cross-browser-matrix.md  What was tested where, and how
  regression-checklist.md  10-minute pre-release smoke and regression pass
  test-summary-report.md   Go/no-go recommendation
  evidence/                Screenshots
tests/                     Playwright tests (Page Object pattern)
  todo-core.spec.ts        Regression suite for working features
  known-bugs.spec.ts       One test per open bug, marked as an expected failure until it's fixed
templates/                 My bug report, test case and test plan templates
.github/workflows/         CI: runs the suite on every push
```

## Run the tests yourself

```bash
npm ci
npm run setup:aut           # downloads the exact build that was tested
npx playwright install      # first time only
npm test                    # desktop and mobile Chromium
npm run test:all-browsers   # + Firefox, WebKit, iPhone emulation
npm run report              # opens the HTML report
```

## How I work
- **One bug per report**, a title you can understand without opening it, exact steps, expected result *with its source*, actual result, and evidence.
- **Separate facts from guesses.** Emulated results are labelled as emulated, and a suggested priority is labelled as a suggestion.
- **Turn bugs into regression tests**, so a fixed bug can't come back unnoticed.

## Contact
_[email] · [LinkedIn] · [City, Country] · Available for remote, task-based work_
