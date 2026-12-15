import { test } from '@playwright/test';
import { TodoPage } from './todo-page';

// Not a test suite: captures the screenshots attached to the bug reports.
const out = (name: string) => `projects/todomvc/evidence/${name}.png`;

test('evidence BUG-001', async ({ page }) => {
  const app = new TodoPage(page);
  await app.goto();
  await app.newTodo.fill("it'd rain");
  await page.screenshot({ path: out('BUG-001-a-typed') });
  await app.newTodo.press('Enter');
  await app.add("Watch '80s movies");
  await page.screenshot({ path: out('BUG-001-b-displayed') });
});

test('evidence BUG-002', async ({ page }) => {
  const app = new TodoPage(page);
  await app.goto();
  await app.add('Pay rent', 'Buy milk');
  await page.screenshot({ path: out('BUG-002-a-before-reload') });
  await page.reload();
  await page.screenshot({ path: out('BUG-002-b-after-reload') });
});

test('evidence BUG-003', async ({ page }) => {
  const app = new TodoPage(page);
  await app.goto('#/foo');
  await app.add('Where did I go?');
  await page.screenshot({ path: out('BUG-003-counter-but-no-item') });
});

test('evidence BUG-006', async ({ browser }) => {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  const app = new TodoPage(page);
  await app.goto();
  await app.add('Swipe? Tap? How do I delete this?');
  await page.screenshot({ path: out('BUG-006-no-delete-control') });
  await ctx.close();
});
