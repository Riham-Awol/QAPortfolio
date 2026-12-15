# Paid trial task (4–6 hours) — playbook

## Before you start (15 min)
- Read the brief twice. List the scope, out-of-scope items, deliverables and deadline.
- Send any questions **in one message, early**. Write down your assumptions if there's no reply.
- Prepare a clean browser profile or incognito window, a screen recorder, and a notes file with a timestamp for each finding.

## Suggested time split (5 h example)
| Time | Activity | Output |
|---|---|---|
| 0:30 | Explore the product, read the spec | Short feature list / risk list |
| 0:30 | One-page test plan | `templates/test-plan-template.md` |
| 1:00 | Write test cases for the highest-risk areas | 15–25 cases |
| 1:45 | Execute + exploratory sessions + device/browser checks | Results + bugs |
| 0:45 | Write and polish bug reports | Each one reproduced twice, with evidence |
| 0:30 | Summary report + re-read everything | Recommendation, coverage, what wasn't tested |

## Quality bar for submission
- [ ] Every bug: clear title, exact steps, expected (with source) vs actual, environment, evidence, reproduction rate
- [ ] One bug per report; no duplicates; severity justified
- [ ] Test cases are checkable (no "works correctly")
- [ ] Summary states what was **not** tested and why
- [ ] Spelling and grammar checked; files named consistently (BUG-001, TC-LOGIN-01…)
- [ ] Delivered **before** the deadline, in the requested format (Google Sheets / Jira / Markdown / PDF)

## Delivery message template
> Hi <name>, the trial task is complete and attached.
> **Summary:** tested <scope> on <browsers/devices>. <N> test cases (<P> passed, <F> failed), <B> bugs reported: <x> critical, <y> major…
> **Top issue:** <one line about the most important bug>.
> **Not covered:** <items> because <reason>.
> Time spent: <h> h. Happy to clarify anything.
