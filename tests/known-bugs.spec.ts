import { test, expect } from '@playwright/test';
import { TodoPage } from './todo-page';

/**
 * Regression tests for open bugs.
 * Each test describes the CORRECT behaviour and is marked test.fail() while the bug is open,
 * so the suite stays green. When a developer fixes the bug, the test starts passing,
 * Playwright reports "expected to fail but passed", and we remove the test.fail() line:
 * the bug is then guarded against coming back (regression).
 */

let app: TodoPage;
test.beforeEach(async ({ page }) => {
  app = new TodoPage(page);
  await app.goto();
});

test('BUG-001 / TC-ADD-07 apostrophe followed by a letter or digit is displayed as typed', async () => {
  test.fail(true, "BUG-001: \"it'd\" renders as \"itɽ\"");
  await app.add("it'd rain", "Watch '80s movies");
  await app.expectTitles(["it'd rain", "Watch '80s movies"]);
});

test('BUG-001 / TC-EDT-07 edited title with apostrophe stays correct after changing filter', async () => {
  test.fail(true, 'BUG-001: label is correct right after editing, corrupted after re-render');
  await app.add('draft');
  const edit = await app.startEdit('draft');
  await edit.fill("Rewatch 'Fargo' tonight");
  await edit.press('Enter');
  await expect(app.labels).toHaveText(["Rewatch 'Fargo' tonight"]); // passes: set via textContent
  await app.filter('Active');
  await expect(app.labels).toHaveText(["Rewatch 'Fargo' tonight"]); // fails: "'F" is read as the character U+027F
});

test('BUG-002 / TC-PER-01 todos are kept after reloading the page', async ({ page }) => {
  test.fail(true, 'BUG-002: data is stored in memory only');
  await app.add('Survive reload');
  await page.reload();
  await expect(app.labels).toHaveText(['Survive reload']);
});

test('BUG-003 / TC-FLT-06 unknown route does not throw and new todos are visible', async ({ page }) => {
  test.fail(true, 'BUG-003: #/foo throws "this[i] is not a function"');
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await app.goto('#/foo');
  await app.add('Visible?');
  await expect(app.count).toHaveText('1 item left');
  await expect(app.labels).toHaveText(['Visible?']);
  expect(errors).toEqual([]);
});

test('BUG-004 / TC-A11Y-01 "Mark all as complete" checkbox has an accessible name', async ({ page }) => {
  test.fail(true, 'BUG-004: <label for="toggle-all"> points to an id that does not exist');
  await app.add('x');
  await expect(page.getByRole('checkbox', { name: 'Mark all as complete' })).toHaveCount(1);
});

test('BUG-005 / TC-A11Y-02 delete button has an accessible name', async ({ page }) => {
  test.fail(true, 'BUG-005: <button class="destroy"> has no text or aria-label');
  await app.add('x');
  await app.item('x').hover();
  await expect(page.getByRole('button', { name: /delete|remove/i })).toHaveCount(1);
});

test('BUG-007 / TC-ADD-11 clicking away from the input does not create a todo', async ({ page }) => {
  test.fail(true, 'BUG-007: input listens to "change", which also fires on blur');
  await app.add('existing');
  await app.newTodo.fill('half-typed thought');
  await page.locator('h1').click();
  await expect(app.labels).toHaveText(['existing']);
});

test('BUG-008 / TC-ADD-12 a new todo is appended to the end of the list', async () => {
  test.fail(true, 'BUG-008: new todos are inserted at the top (template reverses the list)');
  await app.add('first', 'second', 'third');
  await expect(app.labels).toHaveText(['first', 'second', 'third']);
});
