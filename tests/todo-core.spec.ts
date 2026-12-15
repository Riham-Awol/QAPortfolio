import { test, expect } from '@playwright/test';
import { TodoPage } from './todo-page';

// Test IDs (TC-xxx) map 1:1 to projects/todomvc/test-cases.md

let app: TodoPage;
test.beforeEach(async ({ page }) => {
  app = new TodoPage(page);
  await app.goto();
});

test.describe('Add todo', () => {
  test('TC-ADD-01 input is focused on page load', async () => {
    await expect(app.newTodo).toBeFocused();
  });

  test('TC-ADD-02 Enter adds a todo and clears the input', async () => {
    await app.add('Buy milk');
    await expect(app.labels).toHaveText(['Buy milk']);
    await expect(app.newTodo).toHaveValue('');
  });

  test('TC-ADD-03 empty input does not add a todo', async () => {
    await app.newTodo.press('Enter');
    await expect(app.items).toHaveCount(0);
  });

  test('TC-ADD-04 whitespace-only input does not add a todo', async () => {
    await app.add('     ');
    await expect(app.items).toHaveCount(0);
  });

  test('TC-ADD-05 leading and trailing spaces are trimmed', async () => {
    await app.add('   Pay rent   ');
    await expect(app.labels.first()).toHaveJSProperty('textContent', 'Pay rent');
  });

  test('TC-ADD-06 HTML is shown as text, not executed', async ({ page }) => {
    let dialog = false;
    page.on('dialog', async (d) => { dialog = true; await d.dismiss(); });
    await app.add('<img src=x onerror=alert(1)>', '<b>bold</b>');
    await app.expectTitles(['<img src=x onerror=alert(1)>', '<b>bold</b>']);
    await expect(page.locator('.todo-list img, .todo-list b')).toHaveCount(0);
    expect(dialog).toBe(false);
  });

  test('TC-ADD-08 unicode and emoji are displayed correctly', async () => {
    await app.add('Café ☕ — 日本語 ✅');
    await expect(app.labels).toHaveText(['Café ☕ — 日本語 ✅']);
  });

  test('TC-ADD-09 very long title wraps without horizontal scroll', async ({ page }) => {
    await app.add('A'.repeat(400));
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
  });

  test('TC-ADD-10 list and footer are hidden when there are no todos', async () => {
    await expect(app.main).toBeHidden();
    await expect(app.footer).toBeHidden();
    await app.add('x');
    await expect(app.main).toBeVisible();
    await expect(app.footer).toBeVisible();
  });
});

test.describe('Counter', () => {
  test('TC-CNT-02 the number is wrapped in <strong>', async ({ page }) => {
    await app.add('one', 'two');
    await expect(page.locator('.todo-count strong')).toHaveText('2');
  });

  test('TC-CNT-01 counter uses correct singular and plural', async () => {
    await app.add('one');
    await expect(app.count).toHaveText('1 item left');
    await app.add('two');
    await expect(app.count).toHaveText('2 items left');
    await app.toggleAll.click();
    await expect(app.count).toHaveText('0 items left');
  });
});

test.describe('Complete todos', () => {
  test('TC-CMP-01 marking a todo complete styles it and updates the counter', async () => {
    await app.add('a', 'b');
    await app.toggle('a');
    await expect(app.item('a')).toHaveClass(/completed/);
    await expect(app.count).toHaveText('1 item left');
  });

  test('TC-CMP-02 un-marking a completed todo makes it active again', async () => {
    await app.add('a');
    await app.toggle('a');
    await app.toggle('a');
    await expect(app.item('a')).not.toHaveClass(/completed/);
    await expect(app.count).toHaveText('1 item left');
  });

  test('TC-CMP-03 "Mark all as complete" completes every todo', async () => {
    await app.add('a', 'b', 'c');
    await app.toggleAll.click();
    await expect(app.page.locator('.todo-list li.completed')).toHaveCount(3);
  });

  test('TC-CMP-04 clicking "Mark all" again un-completes every todo', async () => {
    await app.add('a', 'b');
    await app.toggleAll.click();
    await app.toggleAll.click();
    await expect(app.page.locator('.todo-list li.completed')).toHaveCount(0);
  });

  test('TC-CMP-05 "Mark all" checkbox reflects state when items are toggled one by one', async ({ page }) => {
    await app.add('a', 'b');
    await app.toggle('a');
    await app.toggle('b');
    await expect(page.locator('.toggle-all')).toBeChecked();
    await app.toggle('a');
    await expect(page.locator('.toggle-all')).not.toBeChecked();
  });
});

test.describe('Edit todo', () => {
  test('TC-EDT-01 double-click opens edit mode with the current title', async () => {
    await app.add('Original');
    const edit = await app.startEdit('Original');
    await expect(edit).toBeVisible();
    await expect(edit).toBeFocused();
    await expect(edit).toHaveValue('Original');
    await expect(app.item('Original').locator('.toggle')).toBeHidden();
  });

  test('TC-EDT-02 Enter saves the edit', async () => {
    await app.add('Original');
    const edit = await app.startEdit('Original');
    await edit.fill('Changed');
    await edit.press('Enter');
    await expect(app.labels).toHaveText(['Changed']);
  });

  test('TC-EDT-03 leaving the field (blur) saves the edit', async () => {
    await app.add('Original');
    const edit = await app.startEdit('Original');
    await edit.fill('Changed by blur');
    await app.page.locator('h1').click();
    await expect(app.labels).toHaveText(['Changed by blur']);
  });

  test('TC-EDT-04 edited title is trimmed', async () => {
    await app.add('Original');
    const edit = await app.startEdit('Original');
    await edit.fill('   Trimmed   ');
    await edit.press('Enter');
    await expect(app.labels.first()).toHaveJSProperty('textContent', 'Trimmed');
  });

  test('TC-EDT-05 saving an empty title deletes the todo', async () => {
    await app.add('Delete me', 'Keep me');
    const edit = await app.startEdit('Delete me');
    await edit.fill('   ');
    await edit.press('Enter');
    await expect(app.labels).toHaveText(['Keep me']);
  });

  test('TC-EDT-06 Escape cancels the edit and keeps the old title', async () => {
    await app.add('Original');
    const edit = await app.startEdit('Original');
    await edit.fill('Should not save');
    await edit.press('Escape');
    await expect(app.labels).toHaveText(['Original']);
    await expect(app.page.locator('.todo-list li.editing')).toHaveCount(0);
  });
});

test.describe('Delete and clear', () => {
  test('TC-DEL-01 the × button deletes only that todo', async () => {
    await app.add('a', 'b', 'c');
    await app.remove('b');
    await app.expectTitles(['a', 'c']);
    await expect(app.count).toHaveText('2 items left');
  });

  test('TC-CLR-01 "Clear completed" is hidden until a todo is completed', async () => {
    await app.add('a');
    await expect(app.clearCompleted).toBeHidden();
    await app.toggle('a');
    await expect(app.clearCompleted).toBeVisible();
  });

  test('TC-CLR-02 "Clear completed" removes only completed todos', async () => {
    await app.add('a', 'b', 'c');
    await app.toggle('a');
    await app.toggle('c');
    await app.clearCompleted.click();
    await expect(app.labels).toHaveText(['b']);
    await expect(app.clearCompleted).toBeHidden();
  });
});

test.describe('Filters and routing', () => {
  test.beforeEach(async () => {
    await app.add('active one', 'done one');
    await app.toggle('done one');
  });

  test('TC-FLT-01 Active shows only active todos', async () => {
    await app.filter('Active');
    await expect(app.labels).toHaveText(['active one']);
    await expect(app.page).toHaveURL(/#\/active$/);
  });

  test('TC-FLT-02 Completed shows only completed todos', async () => {
    await app.filter('Completed');
    await expect(app.labels).toHaveText(['done one']);
  });

  test('TC-FLT-03 All shows every todo', async () => {
    await app.filter('Completed');
    await app.filter('All');
    await app.expectTitles(['active one', 'done one']);
  });

  test('TC-FLT-04 completing a todo in the Active view removes it from the view', async () => {
    await app.filter('Active');
    await app.toggle('active one');
    await expect(app.items).toHaveCount(0);
    await expect(app.count).toHaveText('0 items left');
  });

  test('TC-FLT-07 selected filter is kept after page reload', async ({ page }) => {
    await app.filter('Completed');
    await page.reload();
    await expect(page.locator('.filters a.selected')).toHaveText('Completed');
  });

  test('TC-FLT-05 browser Back button returns to the previous filter', async ({ page }) => {
    await app.filter('Active');
    await app.filter('Completed');
    await page.goBack();
    await expect(page.locator('.filters a.selected')).toHaveText('Active');
    await expect(app.labels).toHaveText(['active one']);
  });
});
