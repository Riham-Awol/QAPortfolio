// Page Object: payment receipt with the reversal action.
class ReceiptPage {
  constructor(page) {
    this.page = page;
    this.heading = page.getByRole('heading', { name: /^Receipt TXN-\d{6}$/ });
    this.status = page.getByTestId('status');
    this.amount = page.getByTestId('amount');
    this.reverseButton = page.getByRole('button', { name: 'Reverse payment' });
    this.error = page.getByRole('alert');
  }
  async transactionId() { return (await this.heading.textContent()).replace('Receipt ', '').trim(); }
  async reverse() { await this.reverseButton.click(); }
}
module.exports = { ReceiptPage };
