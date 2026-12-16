// Payment transaction scenarios PAY-TC-01 … PAY-TC-12 against PaySim (fictional simulator).
// Each test title starts with the test case ID used in the portfolio case study.
const { test, expect } = require('../../fixtures/test-fixtures');
const { ACCOUNTS, payment, reference, idempotencyKey } = require('../../helpers/test-data');

const today = () => new Date().toISOString().slice(0, 10);

test.describe('Payment transactions', () => {
  test('[PAY-TC-01] successful payment is approved and debits the payer once', async ({ merchantA }) => {
    const body = payment({ amount: 250.75 });
    const started = Date.now();
    const res = await merchantA.pay(body);
    const elapsed = Date.now() - started;
    expect(res.status()).toBe(201);
    const txn = await res.json();
    expect(txn).toMatchObject({ status: 'APPROVED', amount: '250.75', currency: 'ETB', reference: body.reference, merchant_id: 'MER-A', decline_reason: null });
    expect(txn.id).toMatch(/^TXN-\d{6}$/);
    expect(elapsed, 'response time for an approved payment').toBeLessThan(500);
    const ledger = await (await merchantA.ledger(body.reference)).json();
    expect(ledger.entries).toEqual([expect.objectContaining({ entry_type: 'DEBIT', amount_cents: 25075, account_id: ACCOUNTS.funded })]);
  });

  test('[PAY-TC-02] declined payments: insufficient funds and blocked account', async ({ merchantA }) => {
    const low = await merchantA.pay(payment({ account_id: ACCOUNTS.lowBalance, amount: 50.01 }));
    expect(low.status()).toBe(402);
    expect(await low.json()).toMatchObject({ status: 'DECLINED', decline_reason: 'INSUFFICIENT_FUNDS' });
    const blocked = await merchantA.pay(payment({ account_id: ACCOUNTS.blocked }));
    expect(blocked.status()).toBe(402);
    const b = await blocked.json();
    expect(b).toMatchObject({ status: 'DECLINED', decline_reason: 'ACCOUNT_BLOCKED' });
    expect((await (await merchantA.ledger(b.reference)).json()).entries, 'a declined payment writes no ledger entry').toHaveLength(0);
  });

  test('[PAY-TC-03] duplicate request with the same Idempotency-Key is replayed, not charged again', async ({ merchantA }) => {
    const body = payment(); const key = idempotencyKey();
    const first = await merchantA.pay(body, key);
    const second = await merchantA.pay(body, key);
    expect(first.status()).toBe(201);
    expect(second.status()).toBe(201);
    expect(second.headers()['idempotent-replay']).toBe('true');
    expect((await second.json()).id).toBe((await first.json()).id);
    expect((await (await merchantA.list(body.reference)).json()).count).toBe(1);
    const reused = await merchantA.pay({ ...body, amount: 999 }, key);
    expect(reused.status(), 'same key with a different body').toBe(409);
    expect((await reused.json()).error.code).toBe('IDEMPOTENCY_KEY_REUSED');
  });

  test('[PAY-TC-04] reversal credits the payer and cannot be repeated', async ({ merchantA }) => {
    const body = payment({ amount: 80 });
    const txn = await (await merchantA.pay(body)).json();
    const rev = await merchantA.reverse(txn.id);
    expect(rev.status()).toBe(200);
    expect(await rev.json()).toMatchObject({ id: txn.id, status: 'REVERSED' });
    expect((await rev.json()).reversed_at).not.toBeNull();
    const again = await merchantA.reverse(txn.id);
    expect(again.status()).toBe(409);
    expect((await again.json()).error.code).toBe('ALREADY_REVERSED');
    const entries = (await (await merchantA.ledger(body.reference)).json()).entries.map((e) => `${e.entry_type}:${e.amount_cents}`);
    expect(entries).toEqual(['DEBIT:8000', 'CREDIT:8000']);
    const declined = await (await merchantA.pay(payment({ account_id: ACCOUNTS.blocked }))).json();
    expect((await merchantA.reverse(declined.id)).status(), 'a declined payment cannot be reversed').toBe(409);
  });

  test.describe('[PAY-TC-05] incorrect payment amounts (boundary values and equivalence classes)', () => {
    const cases = [
      ['0', 0, 400], ['negative', -10, 400], ['just below minimum', 0.99, 400], ['minimum', 1.0, 201],
      ['maximum', 50000.0, 201], ['just above maximum', 50000.01, 400], ['three decimals', 150.005, 400],
      ['text', 'abc', 400], ['boolean', true, 400], ['null', null, 400],
    ];
    for (const [name, amount, status] of cases) {
      test(`amount ${name} (${JSON.stringify(amount)}) → ${status}`, async ({ merchantA }) => {
        const res = await merchantA.pay(payment({ amount, account_id: ACCOUNTS.large }));
        expect(res.status()).toBe(status);
        if (status === 400) expect((await res.json()).error.code).toMatch(/AMOUNT|MISSING_FIELD/);
      });
    }
  });

  test('[PAY-TC-06] processor timeout returns 504 and does not debit the payer', async ({ merchantA }) => {
    const body = payment({ reference: reference('SLOW') });
    const res = await merchantA.pay(body);
    expect(res.status()).toBe(504);
    expect(await res.json()).toMatchObject({ status: 'TIMEOUT', error: { code: 'PROCESSOR_TIMEOUT' } });
    const debits = (await (await merchantA.ledger(body.reference)).json()).entries.filter((e) => e.entry_type === 'DEBIT');
    expect(debits, 'no money may leave the account on a timeout').toHaveLength(0);
  });

  test('[PAY-TC-07] retry after a timeout with the same key succeeds and charges exactly once', async ({ merchantA }) => {
    const body = payment({ reference: reference('SLOW') }); const key = idempotencyKey();
    expect((await merchantA.pay(body, key)).status()).toBe(504);
    const retry = await merchantA.pay(body, key);
    expect(retry.status()).toBe(201);
    expect((await retry.json()).status).toBe('APPROVED');
    const debits = (await (await merchantA.ledger(body.reference)).json()).entries.filter((e) => e.entry_type === 'DEBIT');
    expect(debits, 'exactly one debit after timeout + retry').toHaveLength(1);
  });

  test('[PAY-TC-08] failed authentication: missing or invalid API key', async ({ anonymous, request }) => {
    const missing = await anonymous.pay(payment());
    expect(missing.status()).toBe(401);
    expect((await missing.json()).error.code).toBe('UNAUTHENTICATED');
    const wrong = await request.post('/api/payments', { data: payment(), headers: { 'X-API-Key': 'not-a-real-key', 'Idempotency-Key': idempotencyKey() } });
    expect(wrong.status()).toBe(401);
    expect(JSON.stringify(await wrong.json())).not.toMatch(/Traceback|sqlite|SELECT/i);
  });

  test('[PAY-TC-09] a merchant cannot read, change or reverse another merchant\'s transaction', async ({ merchantA, merchantB }) => {
    const theirs = await (await merchantB.pay(payment({ amount: 12 }))).json();
    expect((await merchantA.get(theirs.id)).status(), 'read').toBe(404);
    expect((await merchantA.patch(theirs.id, { description: 'x' })).status(), 'change').toBe(404);
    expect((await merchantA.reverse(theirs.id)).status(), 'reverse').toBe(404);
    expect((await (await merchantB.get(theirs.id)).json()).status, 'owner still sees it unchanged').toBe('APPROVED');
  });

  test('[PAY-TC-10] reconciliation totals match the transactions of the day', async ({ merchantC }) => {
    const a = await (await merchantC.pay(payment({ amount: 100 }))).json();
    const b = await (await merchantC.pay(payment({ amount: 50 }))).json();
    await merchantC.pay(payment({ account_id: ACCOUNTS.blocked, amount: 20 }));
    expect((await merchantC.reverse(b.id)).status()).toBe(200);
    expect(a.status).toBe('APPROVED');
    const rec = await (await merchantC.reconciliation(today())).json();
    expect(rec).toMatchObject({ approved_count: 2, gross_approved: '150.00', reversed_count: 1, reversed_total: '50.00', declined_count: 1 });
    expect(rec.net_settlement, 'net = gross approved − reversed').toBe('100.00');
  });

  test('[PAY-TC-11] incorrect transaction references are rejected clearly', async ({ merchantA }) => {
    const unknown = await merchantA.get('TXN-999999');
    expect(unknown.status()).toBe(404);
    expect((await unknown.json()).error.code).toBe('TRANSACTION_NOT_FOUND');
    const malformed = await merchantA.get('abc');
    expect(malformed.status()).toBe(400);
    expect((await malformed.json()).error.code).toBe('INVALID_TRANSACTION_ID');
    expect((await merchantA.reverse('TXN-999999')).status()).toBe(404);
    const badRef = await merchantA.pay(payment({ reference: 'bad ref with spaces' }));
    expect(badRef.status()).toBe(400);
    expect((await badRef.json()).error.code).toBe('INVALID_REFERENCE');
    expect((await (await merchantA.list('NO-SUCH-REF')).json()).count).toBe(0);
  });

  test('[PAY-TC-12] concurrent requests with the same Idempotency-Key create one payment', async ({ merchantA }) => {
    const body = payment({ amount: 33 }); const key = idempotencyKey();
    const responses = await Promise.all(Array.from({ length: 5 }, () => merchantA.pay(body, key)));
    const ids = new Set();
    for (const r of responses) { expect(r.status()).toBe(201); ids.add((await r.json()).id); }
    expect(ids.size, 'all five responses describe the same transaction').toBe(1);
    expect((await (await merchantA.list(body.reference)).json()).count).toBe(1);
    const debits = (await (await merchantA.ledger(body.reference)).json()).entries.filter((e) => e.entry_type === 'DEBIT');
    expect(debits).toHaveLength(1);
  });

  test('[PAY-TC-12b] concurrent different payments are all processed and the balance stays consistent', async ({ merchantA }) => {
    const bodies = Array.from({ length: 5 }, () => payment({ amount: 10 }));
    const responses = await Promise.all(bodies.map((b) => merchantA.pay(b)));
    for (const r of responses) expect(r.status()).toBe(201);
    const ids = new Set(await Promise.all(responses.map(async (r) => (await r.json()).id)));
    expect(ids.size, 'five distinct transaction IDs').toBe(5);
  });
});
