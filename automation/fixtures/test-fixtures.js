// Custom fixtures: an API client per merchant and a signed-in console page.
const base = require('@playwright/test');
const { PaymentsApi } = require('../helpers/payments-api');
const { KEYS } = require('../helpers/test-data');
const { LoginPage } = require('../pages/LoginPage');
const { PaymentsPage } = require('../pages/PaymentsPage');

const test = base.test.extend({
  merchantA: async ({ request }, use) => use(new PaymentsApi(request, KEYS.merchantA)),
  merchantB: async ({ request }, use) => use(new PaymentsApi(request, KEYS.merchantB)),
  merchantC: async ({ request }, use) => use(new PaymentsApi(request, KEYS.merchantC)),
  anonymous: async ({ request }, use) => use(new PaymentsApi(request, null)),
  signedIn: async ({ page }, use) => {
    const login = new LoginPage(page);
    await login.goto();
    await login.signIn('MER-B', process.env.PAYSIM_PASSWORD_B || 'demo-pass-b');
    const payments = new PaymentsPage(page);
    await base.expect(payments.heading).toBeVisible();
    await use(payments);
  },
});

module.exports = { test, expect: base.expect };
