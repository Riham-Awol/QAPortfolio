# Test Cases — TodoMVC (JavaScript ES6)

**Executed:** December 2026 on Chromium 158 (desktop) and Pixel 7 emulation · **Total:** 40 · **Passed:** 31 · **Failed:** 9

Also available as [test-cases.csv](test-cases.csv), which you can import into Excel, Google Sheets, TestRail, Xray or Zephyr.


## Add

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-ADD-01 | Input is focused on page load | App opened, no todos | 1. Open the app | Cursor is in 'What needs to be done?' input | High | ✅ Pass |
| TC-ADD-02 | Enter adds a todo and clears the input | No todos | 1. Type 'Buy milk'<br>2. Press Enter | 'Buy milk' is shown in the list; input is empty; counter shows '1 item left' | High | ✅ Pass |
| TC-ADD-03 | Empty input does not add a todo | No todos | 1. Click the input<br>2. Press Enter | Nothing is added; list and footer stay hidden | High | ✅ Pass |
| TC-ADD-04 | Whitespace-only input does not add a todo | No todos | 1. Type 5 spaces<br>2. Press Enter | Nothing is added | Medium | ✅ Pass |
| TC-ADD-05 | Leading/trailing spaces are trimmed | No todos | 1. Type '   Pay rent   '<br>2. Press Enter | Todo shows 'Pay rent' with no surrounding spaces | Medium | ✅ Pass |
| TC-ADD-06 | HTML is shown as text, not run | No todos | 1. Add '&lt;img src=x onerror=alert(1)&gt;'<br>2. Add '&lt;b&gt;bold&lt;/b&gt;' | Both titles shown exactly as typed; no image, no bold text, no alert | High | ✅ Pass |
| TC-ADD-07 | Apostrophe followed by a letter/digit is shown as typed | No todos | 1. Add "it'd rain"<br>2. Add "Watch '80s movies" | Titles shown exactly as typed | High | ❌ Fail — [BUG-001](bug-reports/BUG-001.md) |
| TC-ADD-08 | Unicode and emoji are shown correctly | No todos | 1. Add 'Café ☕ — 日本語 ✅' | Title shown exactly as typed | Medium | ✅ Pass |
| TC-ADD-09 | Very long title wraps without horizontal scroll | No todos | 1. Add a 400-character title with no spaces | Text wraps inside the card; the page does not scroll sideways | Low | ✅ Pass |
| TC-ADD-10 | List and footer are hidden when empty | No todos | 1. Open the app<br>2. Add one todo | Step 1: list and footer hidden. Step 2: both visible | Medium | ✅ Pass |
| TC-ADD-11 | Clicking away from the input does not create a todo | 1 todo exists | 1. Type 'half-typed thought'<br>2. Click the 'todos' heading (do not press Enter) | No new todo is created; the text stays in the input (spec: Enter creates a todo) | Low | ❌ Fail — [BUG-007](bug-reports/BUG-007.md) |
| TC-ADD-12 | New todo is appended to the end of the list | No todos | 1. Add 'first', 'second', 'third' | List order is first, second, third (spec: 'appends it to the todo list') | Low | ❌ Fail — [BUG-008](bug-reports/BUG-008.md) |

## Counter

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-CNT-01 | Correct singular/plural | No todos | 1. Add 1 todo<br>2. Add a 2nd todo<br>3. Click 'Mark all as complete' | '1 item left' → '2 items left' → '0 items left' | Medium | ✅ Pass |
| TC-CNT-02 | Number is wrapped in &lt;strong&gt; | 2 todos | 1. Inspect the counter | The number '2' is inside a &lt;strong&gt; element (spec) | Low | ✅ Pass |

## Complete

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-CMP-01 | Mark a todo complete | Todos 'a' and 'b' | 1. Click the circle next to 'a' | 'a' is struck through; counter shows '1 item left' | High | ✅ Pass |
| TC-CMP-02 | Un-mark a completed todo | 'a' completed | 1. Click the circle next to 'a' again | 'a' is no longer struck through; counter goes up by 1 | High | ✅ Pass |
| TC-CMP-03 | Mark all as complete | 3 active todos | 1. Click the ❯ 'Mark all' arrow | All 3 todos completed | High | ✅ Pass |
| TC-CMP-04 | Un-mark all | All todos completed | 1. Click the ❯ arrow again | All todos active again | Medium | ✅ Pass |
| TC-CMP-05 | 'Mark all' state follows single toggles | Todos 'a' and 'b' | 1. Complete 'a' and 'b' one by one<br>2. Un-complete 'a' | Step 1: 'Mark all' becomes checked. Step 2: it becomes unchecked | Medium | ✅ Pass |

## Edit

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-EDT-01 | Double-click opens edit mode | Todo 'Original' | 1. Double-click the title | Edit field appears, focused, containing 'Original'; checkbox and × are hidden | High | ✅ Pass |
| TC-EDT-02 | Enter saves the edit | Editing 'Original' | 1. Change text to 'Changed'<br>2. Press Enter | Title is 'Changed'; edit mode closes | High | ✅ Pass |
| TC-EDT-03 | Blur saves the edit | Editing 'Original' | 1. Change text<br>2. Click outside the field | New title is saved | Medium | ✅ Pass |
| TC-EDT-04 | Edited title is trimmed | Editing a todo | 1. Enter '   Trimmed   '<br>2. Press Enter | Title is 'Trimmed' | Medium | ✅ Pass |
| TC-EDT-05 | Empty edit deletes the todo | Todos 'Delete me', 'Keep me' | 1. Edit 'Delete me' to spaces only<br>2. Press Enter | 'Delete me' is removed; 'Keep me' remains | Medium | ✅ Pass |
| TC-EDT-06 | Escape cancels the edit | Editing 'Original' | 1. Type 'Should not save'<br>2. Press Escape | Title stays 'Original'; edit mode closes | High | ✅ Pass |
| TC-EDT-07 | Edited title with apostrophe stays correct after re-render | Todo 'draft' | 1. Edit to "Rewatch 'Fargo' tonight", press Enter<br>2. Click 'Active' | Title stays exactly as typed in both steps | High | ❌ Fail — [BUG-001](bug-reports/BUG-001.md) |

## Delete

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-DEL-01 | × deletes only that todo | Todos a, b, c | 1. Hover 'b'<br>2. Click × | 'b' removed; a and c remain; counter '2 items left' | High | ✅ Pass |
| TC-DEL-02 | Todo can be deleted on a touch device | Phone, 1 todo | 1. Try to delete the todo using touch only | A delete control can be found and used without a mouse | Medium | ❌ Fail — [BUG-006](bug-reports/BUG-006.md) |

## Clear

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-CLR-01 | 'Clear completed' hidden until something is completed | Todo 'a' | 1. Look at the footer<br>2. Complete 'a' | Step 1: button hidden. Step 2: button visible | Medium | ✅ Pass |
| TC-CLR-02 | 'Clear completed' removes only completed todos | a, b, c; a and c completed | 1. Click 'Clear completed' | Only 'b' remains; button hidden | High | ✅ Pass |

## Filters

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-FLT-01 | Active filter | 1 active, 1 completed | 1. Click 'Active' | Only the active todo shown; URL ends in #/active; 'Active' highlighted | High | ✅ Pass |
| TC-FLT-02 | Completed filter | 1 active, 1 completed | 1. Click 'Completed' | Only the completed todo shown | High | ✅ Pass |
| TC-FLT-03 | All filter | On Completed view | 1. Click 'All' | Both todos shown | High | ✅ Pass |
| TC-FLT-04 | Completing a todo in the Active view hides it | On Active view | 1. Complete the visible todo | It disappears from the view; counter '0 items left' | Medium | ✅ Pass |
| TC-FLT-05 | Browser Back returns to the previous filter | Active → Completed | 1. Press browser Back | 'Active' highlighted and Active todos shown | Medium | ✅ Pass |
| TC-FLT-06 | Unknown route is handled | No todos | 1. Open #/foo<br>2. Add 'Visible?' | No JavaScript error; the new todo is visible (e.g. falls back to All) | Medium | ❌ Fail — [BUG-003](bug-reports/BUG-003.md) |
| TC-FLT-07 | Selected filter kept after reload | On Completed view | 1. Reload the page | 'Completed' still highlighted (spec) | Medium | ✅ Pass |

## Persistence

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-PER-01 | Todos survive a page reload | No todos | 1. Add 'Survive reload'<br>2. Reload the page | 'Survive reload' is still in the list (spec: persist to localStorage) | Critical | ❌ Fail — [BUG-002](bug-reports/BUG-002.md) |

## Accessibility

| ID | Title | Precondition | Steps | Expected result | Priority | Result |
|---|---|---|---|---|---|---|
| TC-A11Y-01 | 'Mark all' checkbox has an accessible name | 1 todo | 1. Inspect with a screen reader or the browser accessibility tree | Checkbox is announced as 'Mark all as complete' | Medium | ❌ Fail — [BUG-004](bug-reports/BUG-004.md) |
| TC-A11Y-02 | Delete button has an accessible name | 1 todo | 1. Inspect the × button in the accessibility tree | Button is announced with a name such as 'Delete' | Medium | ❌ Fail — [BUG-005](bug-reports/BUG-005.md) |
