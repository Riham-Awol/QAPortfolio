"""Builds the PaySim Postman collection and the example environment (python3 build_collection.py).
Requests run in order: later ones use variables saved by earlier ones (txn_id, idem_key)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = {"key": "X-API-Key", "value": "{{api_key_a}}"}
B = {"key": "X-API-Key", "value": "{{api_key_b}}"}
J = {"key": "Content-Type", "value": "application/json"}
IK = {"key": "Idempotency-Key", "value": "{{idem_key}}"}

def req(name, method, path, tests, headers=(A,), body=None, pre=None):
    r = {"method": method, "header": list(headers), "url": {"raw": "{{base_url}}" + path, "host": ["{{base_url}}"], "path": [p for p in path.split("?")[0].split("/") if p]}}
    if "?" in path: r["url"]["query"] = [{"key": k, "value": v} for k, v in (q.split("=") for q in path.split("?")[1].split("&"))]
    if body is not None: r["body"] = {"mode": "raw", "raw": json.dumps(body, indent=1)}; r["header"].append(J)
    ev = [{"listen": "test", "script": {"type": "text/javascript", "exec": tests}}]
    if pre: ev.insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre}})
    return {"name": name, "request": r, "event": ev}

new_key = ["pm.collectionVariables.set('idem_key', 'idem-' + pm.variables.replaceIn('{{$guid}}'));",
           "pm.collectionVariables.set('ref', 'PM-' + Math.random().toString(36).slice(2, 10).toUpperCase());"]
pay = lambda amount, acc="ACC-1001", ref="{{ref}}": {"account_id": acc, "amount": amount, "currency": "ETB", "reference": ref}
status = lambda c: f"pm.test('status {c}', () => pm.response.to.have.status({c}));"
code = lambda c: f"pm.test('error code {c}', () => pm.expect(pm.response.json().error.code).to.eql('{c}'));"
fast = "pm.test('response time under 500 ms', () => pm.expect(pm.response.responseTime).to.be.below(500));"

items = [
 req("01 Health check", "GET", "/health", [status(200), "pm.test('reports ok', () => pm.expect(pm.response.json().status).to.eql('ok'));", fast], headers=()),
 req("02 Create payment: approved", "POST", "/api/payments", [status(201), fast,
     "const t = pm.response.json();", "pm.test('approved', () => pm.expect(t.status).to.eql('APPROVED'));",
     "pm.test('amount as a 2-decimal string', () => pm.expect(t.amount).to.eql('150.00'));",
     "pm.test('id format', () => pm.expect(t.id).to.match(/^TXN-\\d{6}$/));", "pm.collectionVariables.set('txn_id', t.id);"],
     headers=(A, IK), body=pay(150.0), pre=new_key),
 req("03 Duplicate request, same key: replayed", "POST", "/api/payments", [status(201), "pm.test('replay header', () => pm.expect(pm.response.headers.get('Idempotent-Replay')).to.eql('true'));",
     "pm.test('same transaction', () => pm.expect(pm.response.json().id).to.eql(pm.collectionVariables.get('txn_id')));"], headers=(A, IK), body=pay(150.0)),
 req("04 Same key, different amount: 409", "POST", "/api/payments", [status(409), code("IDEMPOTENCY_KEY_REUSED")], headers=(A, IK), body=pay(999.0)),
 req("05 Get payment", "GET", "/api/payments/{{txn_id}}", [status(200), "pm.test('matches the created payment', () => { const t = pm.response.json(); pm.expect(t.id).to.eql(pm.collectionVariables.get('txn_id')); pm.expect(t.merchant_id).to.eql('MER-A'); });"]),
 req("06 List by reference", "GET", "/api/payments?reference={{ref}}", [status(200), "pm.test('exactly one payment for the reference', () => pm.expect(pm.response.json().count).to.eql(1));"]),
 req("07 PATCH description", "PATCH", "/api/payments/{{txn_id}}", [status(200), "pm.test('description saved', () => pm.expect(pm.response.json().description).to.eql('Order for table 4'));"], body={"description": "Order for table 4"}),
 req("08 PATCH amount: refused", "PATCH", "/api/payments/{{txn_id}}", [status(400), code("IMMUTABLE_FIELD")], body={"amount": "1.00"}),
 req("09 DELETE payment: refused", "DELETE", "/api/payments/{{txn_id}}", [status(405)]),
 req("10 Reverse payment", "POST", "/api/payments/{{txn_id}}/reversal", [status(200), "pm.test('reversed', () => pm.expect(pm.response.json().status).to.eql('REVERSED'));"]),
 req("11 Reverse again: 409", "POST", "/api/payments/{{txn_id}}/reversal", [status(409), code("ALREADY_REVERSED")]),
 req("12 Declined: insufficient funds", "POST", "/api/payments", [status(402), "pm.test('reason', () => pm.expect(pm.response.json().decline_reason).to.eql('INSUFFICIENT_FUNDS'));"], headers=(A, IK), body=pay(50.01, "ACC-1002"), pre=new_key),
 req("13 Declined: blocked account", "POST", "/api/payments", [status(402), "pm.test('reason', () => pm.expect(pm.response.json().decline_reason).to.eql('ACCOUNT_BLOCKED'));"], headers=(A, IK), body=pay(10.0, "ACC-1003"), pre=new_key),
 req("14 Amount 0: rejected", "POST", "/api/payments", [status(400), code("AMOUNT_OUT_OF_RANGE")], headers=(A, IK), body=pay(0), pre=new_key),
 req("15 Amount with 3 decimals: rejected", "POST", "/api/payments", [status(400), code("INVALID_AMOUNT")], headers=(A, IK), body=pay(150.005), pre=new_key),
 req("16 Amount above maximum: rejected", "POST", "/api/payments", [status(400), code("AMOUNT_OUT_OF_RANGE")], headers=(A, IK), body=pay(50000.01), pre=new_key),
 req("17 No API key: 401", "POST", "/api/payments", [status(401), code("UNAUTHENTICATED")], headers=(IK,), body=pay(10.0), pre=new_key),
 req("18 Invalid API key: 401", "GET", "/api/payments", [status(401), code("UNAUTHENTICATED")], headers=({"key": "X-API-Key", "value": "not-a-real-key"},)),
 req("19 Other merchant reads the payment: 404", "GET", "/api/payments/{{txn_id}}", [status(404), code("TRANSACTION_NOT_FOUND")], headers=(B,)),
 req("20 Unknown transaction: 404", "GET", "/api/payments/TXN-999999", [status(404), code("TRANSACTION_NOT_FOUND")]),
 req("21 Malformed transaction id: 400", "GET", "/api/payments/abc", [status(400), code("INVALID_TRANSACTION_ID")]),
 req("22 Processor timeout: 504", "POST", "/api/payments", [status(504), "pm.test('status TIMEOUT', () => pm.expect(pm.response.json().status).to.eql('TIMEOUT'));"],
     headers=(A, IK), body=pay(75.0, ref="SLOW-{{ref}}"), pre=new_key),
 req("23 Retry with the same key: approved", "POST", "/api/payments", [status(201), "pm.test('approved on retry', () => pm.expect(pm.response.json().status).to.eql('APPROVED'));"], headers=(A, IK), body=pay(75.0, ref="SLOW-{{ref}}")),
 req("24 PUT webhook", "PUT", "/api/merchants/me/webhook", [status(200)], body={"url": "https://shop.example/paysim-hook"}),
 req("25 GET webhook", "GET", "/api/merchants/me/webhook", [status(200), "pm.test('url saved', () => pm.expect(pm.response.json().url).to.eql('https://shop.example/paysim-hook'));"]),
 req("26 DELETE webhook", "DELETE", "/api/merchants/me/webhook", [status(204)]),
 req("27 Reconciliation for today", "GET", "/api/reconciliation?date={{today}}", [status(200),
     "const r = pm.response.json();", "pm.test('all totals present', () => ['approved_count','gross_approved','reversed_count','reversed_total','declined_count','net_settlement'].forEach(k => pm.expect(r).to.have.property(k)));",
     "pm.test('net settlement = gross approved - reversed', () => pm.expect(Number(r.net_settlement)).to.be.closeTo(Number(r.gross_approved) - Number(r.reversed_total), 0.001));"],
     pre=["pm.collectionVariables.set('today', new Date().toISOString().slice(0, 10));"]),
]
coll = {"info": {"name": "PaySim: payment transaction QA (fictional simulator)",
                 "description": "Requests and assertions for PaySim, a fictional payment simulator built for QA practice. Run in order (the folder uses variables from earlier requests). Not a real payment API; all keys are fictional local test values.",
                 "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "item": items, "variable": [{"key": k, "value": ""} for k in ("txn_id", "idem_key", "ref", "today")]}
env = {"name": "PaySim local (example)", "values": [
        {"key": "base_url", "value": "http://127.0.0.1:8790", "enabled": True},
        {"key": "api_key_a", "value": "demo-key-merchant-a", "type": "secret", "enabled": True},
        {"key": "api_key_b", "value": "demo-key-merchant-b", "type": "secret", "enabled": True}],
       "_postman_variable_scope": "environment"}
json.dump(coll, open(os.path.join(HERE, "PaySim.postman_collection.json"), "w"), indent=1)
json.dump(env, open(os.path.join(HERE, "PaySim-local.postman_environment.json"), "w"), indent=1)
print(len(items), "requests")
