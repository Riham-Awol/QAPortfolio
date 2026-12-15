import { type Page, type Locator, expect } from '@playwright/test';

/** Page Object for the TodoMVC app: keeps selectors in one place. */
export class TodoPage {
  readonly newTodo: Locator;
  readonly items: Locator;
  readonly labels: Locator;
  readonly count: Locator;
  readonly toggleAll: Locator;
  readonly clearCompleted: Locator;
  readonly main: Locator;
  readonly footer: Locator;

  constructor(readonly page: Page) {
    this.newTodo = page.locator('.new-todo');
    this.items = page.locator('.todo-list li');
    this.labels = page.locator('.todo-list li label');
    this.count = page.locator('.todo-count');
    this.toggleAll = page.locator('.toggle-all-label');
    this.clearCompleted = page.locator('.clear-completed');
    this.main = page.locator('.main');
    this.footer = page.locator('.footer');
  }

  async goto(hash = '#/') {
    await this.page.goto('/' + hash);
  }

  async add(...titles: string[]) {
    for (const t of titles) {
      await this.newTodo.fill(t);
      await this.newTodo.press('Enter');
    }
  }

  /** Asserts the visible titles, ignoring order (order has its own test: BUG-008). */
  async expectTitles(titles: string[]) {
    await expect.poll(async () => (await this.labels.allTextContents()).sort()).toEqual([...titles].sort());
  }

  item(title: string) {
    return this.items.filter({ has: this.page.locator('label', { hasText: title }) });
  }

  async toggle(title: string) {
    await this.item(title).locator('.toggle').click();
  }

  async remove(title: string) {
    const li = this.item(title);
    await li.hover(); // the delete "×" only appears on hover
    await li.locator('.destroy').click();
  }

  async startEdit(title: string) {
    await this.item(title).locator('label').dblclick();
    return this.page.locator('.todo-list li.editing .edit');
  }

  async filter(name: 'All' | 'Active' | 'Completed') {
    await this.page.getByRole('link', { name, exact: true }).click();
    await expect(this.page.locator('.filters a.selected')).toHaveText(name);
  }
}
