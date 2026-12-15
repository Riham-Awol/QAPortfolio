# Project: TodoMVC (JavaScript ES6) — full test cycle

| | |
|---|---|
| **Product** | [TodoMVC](https://github.com/tastejs/todomvc) `examples/javascript-es6`, a real open-source app used as a reference implementation |
| **Build tested** | commit [`ff43b02`](https://github.com/tastejs/todomvc/commit/ff43b02e59dfa604386bb382034b2cd07c2bcd8a) (2 May 2026), prebuilt `dist/` |
| **Requirements (oracle)** | [TodoMVC App Specification](https://github.com/tastejs/todomvc/blob/master/app-spec.md) |
| **Test window** | December 2026 |
| **Result** | 40 test cases executed (39 automated), **8 bugs reported** (1 critical, 1 major, 4 medium/minor, 2 low) |

## What's in this folder

| Document | What it shows |
|---|---|
| [test-plan.md](test-plan.md) | Scope, approach, environments, entry/exit criteria, risks |
| [test-cases.md](test-cases.md) · [test-cases.csv](test-cases.csv) | 40 test cases with steps, expected results, and the result of each run |
| [bug-reports/](bug-reports/) | 8 bug reports with steps to reproduce, evidence, and the likely root cause |
| [cross-browser-matrix.md](cross-browser-matrix.md) | Browsers and devices covered, and how (automated or manual) |
| [regression-checklist.md](regression-checklist.md) | A 10-minute smoke and regression pass to run before each release |
| [test-summary-report.md](test-summary-report.md) | Release recommendation for stakeholders |
| [evidence/](evidence/) | Screenshots attached to the bug reports |

The automated tests are in [`/tests`](../../tests) at the repository root. They run on every push, in [GitHub Actions](../../.github/workflows/e2e.yml).
