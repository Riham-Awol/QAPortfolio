# GitHub Presentation — Repository Review

I have **not** changed your other repositories. Below is what each one shows a recruiter today, and a suggested "QA" section to paste into its README. Ask me (or do it yourself) before pushing these to the repositories' main branches.

| Repository | Visibility | What a recruiter sees | Action |
|---|---|---|---|
| QAPortfolio | **Private** | This portfolio and application package | **Make public** (Settings → General → Danger Zone → Change visibility) or host it, then merge this branch |
| mentee-mentor (5C) | Private | — | Keep private (client-like project); evidence is reproduced in QAPortfolio. Optionally give a reviewer read access |
| NehasPay (PaySure) | Public | Phase test reports exist, but the README doesn't mention them | Add the QA section below |
| BeautyLux (Yora) | Private | — | Optional: run the Playwright suite and save the report before showing it |
| Portfolio / Riham-Website | Public | Developer portfolio | Add a link to the QA portfolio |
| qa-automation-learning | Not found in this account | — | Push it (or make it visible), re-run, and add a README with current results |

## Suggested README section — NehasPay (PaySure)
```markdown
## Testing

Each build phase ends with a written test report:

| Report | Highlights |
|---|---|
| [Phase 1](PHASE_1_TEST_REPORT.md) | HTTP route checks 9/9 · browser checks 20/20 (desktop 1440×900 + iPhone 13 emulation) |
| [Phase 2](PHASE_2_TEST_REPORT.md) | Password reset, session revocation, account lockout (integration + E2E) |
| [Phase 4](PHASE_4_TEST_REPORT.md) | Integration 108/108 · verification E2E 30/30 (5 consecutive green runs) · auth regression 35/35 |
| [Phase 5](PHASE_5_TEST_REPORT.md) | Integration 145/145 · receipts E2E 24/24 (3 consecutive green runs) |

Bugs found during testing include a sub-cent amount (`1500.001`) that crashed verification and a dashboard chart that never drew its lines.

How to run: `npm test` (integration, needs PostgreSQL + Redis) · see each report for the E2E commands.
Test design and execution: Riham Awol. AI assistance (Claude) was used for parts of the code and documentation.
```

## Suggested README section — qa-automation-learning (when you add it)
```markdown
# QA Automation Learning — Java · Selenium · Cucumber · Maven

Practice project on https://www.saucedemo.com/ and a public API.

## Stack
Java 17 · Selenium WebDriver · Cucumber (Gherkin) · JUnit/TestNG · Maven · REST Assured

## Structure
src/test/java/pages        Page Object Model
src/test/java/steps        Step definitions
src/test/java/hooks        Hooks: browser setup/teardown, screenshot on failure
src/test/resources/features  Feature files (Gherkin)

## Run
mvn clean test                 # all scenarios
mvn test -Dcucumber.filter.tags="@api"

## Latest results (<DATE YOU RE-RAN IT>)
| Suite | Result |
|---|---|
| API scenarios | x / y passed |
| UI scenarios (SauceDemo) | x / y passed — failing scenario: <name, reason> |

What I implemented myself: <list>.
```

## Recommended GitHub profile tweaks
- Bio: "Junior QA Engineer · manual testing, bug reports, Playwright · Addis Ababa, remote"
- Pinned: QAPortfolio, NehasPay, qa-automation-learning, Portfolio
