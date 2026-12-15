# Test Plan — TodoMVC (JavaScript ES6)

**Version:** 1.0 · **Author:** _[Your Name]_ · **Status:** Executed

## 1. Objective
Check that the TodoMVC JavaScript ES6 implementation meets the official TodoMVC App Specification and works on desktop and mobile browsers. Find and report bugs clearly enough that a developer can fix them without asking follow-up questions.

## 2. Scope

**In scope**
| Area | Spec section |
|---|---|
| Creating todos (Enter, trimming, empty input, special characters) | New todo |
| Completing / un-completing a todo, "Mark all as complete" | Item, Mark all as complete |
| Editing (double-click, Enter, blur, Escape, empty title) | Editing |
| Deleting a todo, "Clear completed" | Item, Clear completed button |
| Counter wording and pluralisation | Counter |
| Filters and URL routing (`#/`, `#/active`, `#/completed`, Back button, reload) | Routing |
| Data kept after reload | Persistence |
| Basic accessibility (accessible names, keyboard) | General good practice (WCAG 2.2 4.1.2) |
| Responsive layout and touch use | General good practice |

**Out of scope:** performance and load testing, security testing beyond basic HTML/script injection in the input, the TodoMVC website itself, and the other framework examples.

## 3. Approach
1. **Requirements review.** Read the spec and turn each "should" into one or more test cases ([test-cases.md](test-cases.md)).
2. **Scripted manual testing.** Run each test case and record Pass/Fail.
3. **Exploratory testing (2 × 45-minute sessions).** Charters: *"Explore text input with unusual characters to find display problems"* and *"Explore navigation through URLs and browser history to find state problems"*. BUG-001 and BUG-003 came from these sessions.
4. **Automation.** Turn the stable test cases into Playwright regression tests. Each open bug gets a test that describes the correct behaviour and is marked as an expected failure (see `tests/known-bugs.spec.ts`).
5. **Cross-browser and device testing.** See [cross-browser-matrix.md](cross-browser-matrix.md).

**Test design techniques used:** equivalence partitioning (empty / whitespace / valid / special characters), boundary values (0, 1, 2 items for pluralisation; a 400-character title), state transitions (active ↔ completed ↔ editing), and error guessing (unknown routes, HTML in the input).

## 4. Environments
| Type | Environment |
|---|---|
| Desktop | Chromium 158 on Linux at 1280×720 (automated + manual) |
| Mobile emulation | Pixel 7 profile (412×915, touch, mobile UA) in Chromium |
| CI | GitHub Actions, Ubuntu: Chromium, Firefox, WebKit, iPhone 13 emulation |
| Real devices | _Add your own here, e.g. Windows 11 / Chrome, Android phone / Chrome, iPhone / Safari_ |

The app was served locally from the pinned build with `http-server` (see `scripts/setup-aut.sh`).

## 5. Entry and exit criteria
- **Entry:** the build is reachable, the spec is available, and a smoke test (add, complete, delete) passes.
- **Exit:** every test case has been executed; every failure is logged as a bug with steps and evidence; there are no open Critical bugs, *or* the open ones are accepted in writing by the product owner.

## 6. Bug severity scale
| Severity | Meaning |
|---|---|
| Critical | Data loss, a crash, or a core feature unusable, with no workaround |
| Major | A core feature works incorrectly; a workaround exists |
| Medium | A secondary feature is affected, or an issue affects a specific group of users (for example, screen-reader or touch users) |
| Minor / Low | Cosmetic, or a small deviation from the spec with little user impact |

Priority (P1 = fix now … P4 = fix when convenient) is a *suggestion* for the product owner, who makes the final call.

## 7. Risks and mitigations
| Risk | Mitigation |
|---|---|
| No access to some physical devices | Use emulation for coverage and mark results as "emulated", so they aren't mistaken for real-device results |
| The spec doesn't cover touch devices | Raise the gap as a question in the relevant bug report (BUG-006) instead of guessing |
| Flaky automated tests | Use web-first assertions (no fixed sleeps) and retry once in CI only |

## 8. Deliverables
Test plan, test cases, bug reports, cross-browser matrix, regression checklist, automated tests, and a test summary report — all in this repository.
