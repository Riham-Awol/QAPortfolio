// Thin client for the PaySim REST API. Every method returns the raw Playwright APIResponse,
// so tests can assert on status codes, headers and bodies themselves.
const { idempotencyKey } = require('./test-data');

class PaymentsApi {
  constructor(request, apiKey) {
    this.request = request;
    this.headers = apiKey ? { 'X-API-Key': apiKey } : {};
  }
  pay(body, key = idempotencyKey(), extraHeaders = {}) {
    return this.request.post('/api/payments', { data: body, headers: { ...this.headers, 'Idempotency-Key': key, ...extraHeaders } });
  }
  get(id) { return this.request.get(`/api/payments/${id}`, { headers: this.headers }); }
  list(reference) { return this.request.get('/api/payments', { params: reference ? { reference } : {}, headers: this.headers }); }
  patch(id, data) { return this.request.patch(`/api/payments/${id}`, { data, headers: this.headers }); }
  delete(id) { return this.request.delete(`/api/payments/${id}`, { headers: this.headers }); }
  reverse(id) { return this.request.post(`/api/payments/${id}/reversal`, { headers: this.headers }); }
  reconciliation(date) { return this.request.get('/api/reconciliation', { params: { date }, headers: this.headers }); }
  putWebhook(url) { return this.request.put('/api/merchants/me/webhook', { data: { url }, headers: this.headers }); }
  getWebhook() { return this.request.get('/api/merchants/me/webhook', { headers: this.headers }); }
  deleteWebhook() { return this.request.delete('/api/merchants/me/webhook', { headers: this.headers }); }
  // test-support endpoint (simulator test mode only): ledger entries for a reference
  ledger(reference) { return this.request.get('/__ledger', { params: { reference } }); }
}

module.exports = { PaymentsApi };
