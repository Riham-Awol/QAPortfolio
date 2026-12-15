# Release smoke and regression checklist (about 10 minutes)

Run this on every new build, **before** deeper testing. If any **Smoke** item fails, stop and report the build as blocked.

Build: ________  Browser/device: ________  Tester: ________  Date: ________

## Smoke (blocking)
- [ ] App loads with no console errors; the input is focused
- [ ] Add a todo with Enter
- [ ] Complete a todo; the counter updates
- [ ] Delete a todo
- [ ] Reload: todos are still there *(currently fails — BUG-002)*

## Regression
- [ ] Empty and whitespace-only input is ignored; text is trimmed
- [ ] `<b>x</b>` is shown as text
- [ ] `it'd` and `'80s` are shown as typed *(BUG-001)*
- [ ] Counter: 0 items / 1 item / 2 items
- [ ] Mark all → all completed; again → all active
- [ ] Edit: Enter saves, clicking away saves, Escape cancels, an empty title deletes
- [ ] Clear completed: hidden when nothing is completed; removes only completed todos
- [ ] Filters All / Active / Completed; URL changes; the selected filter is highlighted
- [ ] Back button and reload keep the filter
- [ ] `#/foo` falls back to All, with no error *(BUG-003)*
- [ ] Phone width: no horizontal scroll; a todo can be deleted *(BUG-006)*

## Automated
- [ ] `npm test` is green (expected-failure tests for open bugs count as green)
- [ ] Any "expected to fail but passed" result → a bug was fixed: retest it manually, close the bug, and remove its `test.fail()`
