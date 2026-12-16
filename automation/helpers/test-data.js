// Test data: fictional accounts and generators for unique references and idempotency keys.
const crypto = require('crypto');

const ACCOUNTS = {
  funded: 'ACC-1001',      // 100,000.00
  lowBalance: 'ACC-1002',  // 50.00
  blocked: 'ACC-1003',
  large: 'ACC-1004',       // used for the maximum-amount boundary
  ui: 'ACC-1005',
};

const KEYS = {
  merchantA: process.env.PAYSIM_KEY_A || 'demo-key-merchant-a',
  merchantB: process.env.PAYSIM_KEY_B || 'demo-key-merchant-b',
  merchantC: process.env.PAYSIM_KEY_C || 'demo-key-merchant-c',
};

const uid = () => crypto.randomBytes(4).toString('hex').toUpperCase();
const reference = (prefix = 'ORD') => `${prefix}-${uid()}`;
const idempotencyKey = () => `idem-${crypto.randomUUID()}`;

const payment = (overrides = {}) => ({ account_id: ACCOUNTS.funded, amount: 150.0, currency: 'ETB', reference: reference(), ...overrides });

module.exports = { ACCOUNTS, KEYS, reference, idempotencyKey, payment };
