// Page Object: merchant console sign-in.
class LoginPage {
  constructor(page) {
    this.page = page;
    this.merchantId = page.getByLabel('Merchant ID');
    this.password = page.getByLabel('Password');
    this.submit = page.getByRole('button', { name: 'Sign in' });
    this.error = page.getByRole('alert');
  }
  async goto() { await this.page.goto('/console'); }
  async signIn(merchantId, password) {
    await this.merchantId.fill(merchantId);
    await this.password.fill(password);
    await this.submit.click();
  }
}
module.exports = { LoginPage };
