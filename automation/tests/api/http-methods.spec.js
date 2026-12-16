// REST checks: methods, status codes, response bodies, validation and error handling.
const { test, expect } = require('../../fixtures/test-fixtures');
const { payment, idempotencyKey } = require('../../helpers/test-data');

test.describe('PaySim REST API', () => {
  test('[API-PS-01] GET /health answers 200 with the build version', async ({ request }) => {
    const res = await request.get('/health');
    expect(res.status()).toBe(200);
    expect(await res.json()).toEqual({ status: 'ok', version: expect.stringMatching(/^1\.[01]$/) });
  });

  test('[API-PS-02] GET list returns only the merchant\'s own payments, filtered by reference', async ({ merchantA }) => {
    const body = payment();
    await merchantA.pay(body);
    const res = await merchantA.list(body.reference);
    expect(res.status()).toBe(200);
    const list = await res.json();
    expect(list.count).toBe(1);
    expect(list.data[0]).toMatchObject({ reference: body.reference, merchant_id: 'MER-A' });
    expect(Object.keys(list.data[0]).sort()).toEqual(['account_id', 'amount', 'created_at', 'currency', 'decline_reason', 'description', 'id', 'merchant_id', 'reference', 'reversed_at', 'status']);
  });

  test('[API-PS-03] PATCH changes the description but never the amount', async ({ merchantA }) => {
    const txn = await (await merchantA.pay(payment())).json();
    const ok = await merchantA.patch(txn.id, { description: 'Table 4, two coffees' });
    expect(ok.status()).toBe(200);
    expect((await ok.json()).description).toBe('Table 4, two coffees');
    const bad = await merchantA.patch(txn.id, { amount: '1.00' });
    expect(bad.status()).toBe(400);
    expect((await bad.json()).error.code).toBe('IMMUTABLE_FIELD');
    expect((await (await merchantA.get(txn.id)).json()).amount).toBe(txn.amount);
  });

  test('[API-PS-04] DELETE on a payment is refused with 405', async ({ merchantA }) => {
    const txn = await (await merchantA.pay(payment())).json();
    const res = await merchantA.delete(txn.id);
    expect(res.status()).toBe(405);
    expect((await res.json()).error.message).toContain('reversal');
  });

  test('[API-PS-05] PUT, GET and DELETE the webhook configuration', async ({ merchantB }) => {
    expect((await merchantB.putWebhook('http://insecure.example')).status(), 'http is rejected').toBe(400);
    const put = await merchantB.putWebhook('https://shop.example/paysim-hook');
    expect(put.status()).toBe(200);
    expect((await (await merchantB.getWebhook()).json()).url).toBe('https://shop.example/paysim-hook');
    expect((await merchantB.deleteWebhook()).status()).toBe(204);
    expect((await merchantB.getWebhook()).status()).toBe(404);
  });

  test('[API-PS-06] invalid input: missing fields, wrong currency, broken JSON, missing Idempotency-Key', async ({ merchantA, request }) => {
    const { reference, ...noRef } = payment();
    const missing = await merchantA.pay(noRef);
    expect(missing.status()).toBe(400);
    expect(await missing.json()).toEqual({ error: { code: 'MISSING_FIELD', message: 'reference is required', field: 'reference' } });
    expect((await (await merchantA.pay(payment({ currency: 'EUR' }))).json()).error.code).toBe('INVALID_CURRENCY');
    const broken = await request.post('/api/payments', { data: '{"amount": 10,', headers: { 'X-API-Key': 'demo-key-merchant-a', 'Idempotency-Key': idempotencyKey(), 'Content-Type': 'application/json' } });
    expect(broken.status()).toBe(400);
    expect((await broken.json()).error.code).toBe('INVALID_JSON');
    const noKey = await request.post('/api/payments', { data: payment(), headers: { 'X-API-Key': 'demo-key-merchant-a' } });
    expect(noKey.status()).toBe(400);
    expect((await noKey.json()).error.code).toBe('IDEMPOTENCY_KEY_REQUIRED');
  });

  test('[API-PS-07] unknown route answers JSON 404 without internals', async ({ merchantA, request }) => {
    const res = await request.get('/api/does-not-exist', { headers: { 'X-API-Key': 'demo-key-merchant-a' } });
    expect(res.status()).toBe(404);
    expect(res.headers()['content-type']).toContain('application/json');
    expect(await res.text()).not.toMatch(/Traceback|File "/);
  });
});
