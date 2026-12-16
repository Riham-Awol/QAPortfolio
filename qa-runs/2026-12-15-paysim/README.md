# PaySim test run, 15 Dec 2026 (simulated payment system)

Recorded results for the **Payment Transaction QA** case study
(https://riham-awol.github.io/QAPortfolio/fintech-qa.html).

PaySim (`labs/payment-sim/`) is a fictional payment API written for this portfolio. The runs below are real;
the system, merchants, payers and money are not. No real payment gateway, bank or employer system was tested.

| Folder / file | What it is |
|---|---|
| `playwright-report-v1.0/` | Playwright HTML report on build 1.0 (five planted defects): 29 passed, 6 failed, traces kept |
| `playwright-report-v1.1/` | Playwright HTML report on build 1.1 (fixed): 35 passed |
| `results/results-v1.0.json`, `results-v1.1.json` | Playwright JSON reports: the site reads its figures from these |
| `newman/newman-v1.0.json`, `newman-v1.1.json` | Trimmed Newman summaries of the Postman collection (27 requests, 57 assertions) |
| `results/sql-checks.json` | Output of `labs/payment-sim/sql/run_checks.py` on both databases |
| `db/*.sqlite` | The databases each Playwright run left behind (fictional data) |

## Re-run
```bash
cd automation && npm ci && npx playwright install chromium
npm test              # v1.1
npm run test:v1.0     # v1.0, 6 failures expected
python3 ../labs/payment-sim/sql/run_checks.py out.json ../qa-runs/2026-12-15-paysim/db/*.sqlite
```
