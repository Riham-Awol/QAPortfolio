// UI tests for the merchant console, written with Page Objects and the signedIn fixture.
const { test, expect } = require('../../fixtures/test-fixtures');
const { LoginPage } = require('../../pages/LoginPage');
const { ACCOUNTS, reference } = require('../../helpers/test-data');

test.describe('Merchant console', () => {
  test('[UI-PS-01] wrong password shows an error and no session', async ({ page }) => {
    const login = new LoginPage(page);
    await login.goto();
    await login.signIn('MER-B', 'wrong-password');
    await expect(login.error).toHaveText('Merchant ID or password is incorrect.');
    await page.goto('/console/payments');
    await expect(page).toHaveURL(/\/console$/);
  });

  test('[UI-PS-02] approved payment shows a receipt and appears in the history', async ({ signedIn, page }) => {
    const ref = reference('UI');
    const receipt = await signedIn.pay({ account: ACCOUNTS.ui, amount: '42.50', reference: ref });
    await expect(receipt.heading).toBeVisible();
    await expect(receipt.status).toHaveText('APPROVED');
    await expect(receipt.amount).toHaveText('42.50 ETB');
    await signedIn.goto();
    await expect(signedIn.rowFor(ref)).toContainText('APPROVED');
  });

  test('[UI-PS-03] declined payment explains why', async ({ signedIn }) => {
    const receipt = await signedIn.pay({ account: ACCOUNTS.blocked, amount: '10', reference: reference('UI') });
    await expect(receipt.status).toHaveText('DECLINED · ACCOUNT_BLOCKED');
    await expect(receipt.reverseButton).toHaveCount(0);
  });

  test('[UI-PS-04] invalid amount is rejected with a readable message', async ({ signedIn, page }) => {
    await signedIn.pay({ account: ACCOUNTS.ui, amount: '0.5', reference: reference('UI') });
    await expect(page.getByRole('alert')).toHaveText('amount must be between 1.00 and 50000.00');
  });

  test('[UI-PS-05] reversing a payment updates the receipt status', async ({ signedIn }) => {
    const receipt = await signedIn.pay({ account: ACCOUNTS.ui, amount: '15', reference: reference('UI') });
    await receipt.reverse();
    await expect(receipt.status).toHaveText('REVERSED');
    await expect(receipt.reverseButton).toHaveCount(0);
  });

  test('[UI-PS-06] sign-out ends the session; protected pages redirect to sign-in', async ({ signedIn, page }) => {
    await signedIn.signOut();
    await expect(page.getByRole('heading', { name: 'Merchant console sign-in' })).toBeVisible();
    await page.goto('/console/payments');
    await expect(page).toHaveURL(/\/console$/);
  });
});
