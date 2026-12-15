# Test Summary Report — TodoMVC (JavaScript ES6) @ ff43b02

**Prepared by:** _[Your Name]_ · **Date:** 15 December 2026

## Recommendation: **Not ready for release**
One critical bug remains open: **BUG-002**. Every todo is lost when the page is reloaded, which breaks the main purpose of a todo app and a written requirement in the spec. Release once BUG-002 and BUG-001 are fixed and retested. The other bugs can be scheduled.

## Results
| Metric | Value |
|---|---|
| Test cases | 40 (39 automated, 1 manual) |
| Passed | 31 (78%) |
| Failed | 9 → 8 unique bugs |
| Automated runs | 82 tests passed (core suite on desktop and mobile Chromium, plus expected failures for the 8 open bugs) |
| Exploratory sessions | 2 × 45 min |

## Bugs by severity
| Critical | Major | Medium | Low |
|---|---|---|---|
| 1 (BUG-002) | 1 (BUG-001) | 4 (BUG-003, 004, 005, 006) | 2 (BUG-007, 008) |

## What works well
Adding, completing, editing (Enter, clicking away, Escape, empty title), deleting, Clear completed, the counter, all three filters, Back-button navigation, keeping the filter after reload, trimming whitespace, and protection against HTML/script injection all passed on desktop and mobile Chromium.

## Not tested / limitations
- Physical iOS and Android devices (only emulation was used; see the matrix).
- Firefox and WebKit run only in CI; their first results are pending.
- Performance with a very large number of todos, and screen readers other than the accessibility-tree inspection.

## Next steps
1. Developer fixes BUG-002 and BUG-001 → re-run `npm test`; the matching tests will report "expected to fail but passed".
2. Retest manually, close the bugs, and remove their `test.fail()` markers so they're protected from regressions.
3. Product owner decides on BUG-006 (touch delete pattern).
