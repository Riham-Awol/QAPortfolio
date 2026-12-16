// Page Object: payments list and the "New payment" form.
const { ReceiptPage } = require('./ReceiptPage');

class PaymentsPage {
  constructor(page) {
    this.page = page;
    this.heading = page.getByRole('heading', { name: /^Payments/ });
    this.account = page.getByLabel('Payer account');
    this.amount = page.getByLabel('Amount');
    this.currency = page.getByLabel('Currency');
    this.reference = page.getByLabel('Order reference');
    this.payButton = page.getByRole('button', { name: 'Pay' });
    this.signOutButton = page.getByRole('button', { name: 'Sign out' });
    this.history = page.locator('table tbody tr');
  }
  async goto() { await this.page.goto('/console/payments'); }
  async pay({ account, amount, currency = 'ETB', reference }) {
    await this.account.selectOption(account);
    await this.amount.fill(String(amount));
    await this.currency.selectOption(currency);
    await this.reference.fill(reference);
    await this.payButton.click();
    return new ReceiptPage(this.page);
  }
  rowFor(reference) { return this.history.filter({ hasText: reference }); }
  async signOut() { await this.signOutButton.click(); }
}
module.exports = { PaymentsPage };
