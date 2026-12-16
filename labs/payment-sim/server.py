"""PaySim: a small, fictional payment API and merchant console, built only to practise payment QA.

Nothing here is connected to a real bank, switch or card network. All merchants, accounts,
keys and amounts are invented. Standard library only (http.server + sqlite3).

Two builds share this file:
  SIM_VERSION=1.0  contains deliberately planted defects (PAY-BUG-01 … 05), so the tests have
                   something real to find. Each planted defect is marked with  # PLANTED DEFECT
  SIM_VERSION=1.1  the fixed build (default)

Run:   python3 server.py                     (http://127.0.0.1:8790)
       SIM_VERSION=1.0 PORT=8791 python3 server.py
"""
import hashlib, html, json, os, re, secrets, sqlite3, tempfile, threading, time, uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlparse

VERSION = os.environ.get("SIM_VERSION", "1.1")
BUGGY = VERSION == "1.0"
PORT = int(os.environ.get("PORT", "8790"))
DB = os.environ.get("SIM_DB") or os.path.join(tempfile.gettempdir(), f"paysim-{VERSION}-{PORT}.sqlite")
PROCESSOR_TIMEOUT_S = 1.0          # how long the API waits for the (simulated) processor
MIN_AMOUNT, MAX_AMOUNT = Decimal("1.00"), Decimal("50000.00")
CURRENCIES = {"ETB", "USD"}

# Fictional fixtures. The keys and passwords only work on this local simulator.
MERCHANTS = [("MER-A", "Abebe Coffee (fictional)", "demo-key-merchant-a", "demo-pass-a"),
             ("MER-B", "Blue Nile Books (fictional)", "demo-key-merchant-b", "demo-pass-b"),
             ("MER-C", "Cedar Pharmacy (fictional)", "demo-key-merchant-c", "demo-pass-c")]
ACCOUNTS = [("ACC-1001", "Test payer one", 10_000_000, "active"),   # 100,000.00
            ("ACC-1002", "Test payer low balance", 5_000, "active"),  # 50.00
            ("ACC-1003", "Test payer blocked", 1_000_000, "blocked"),
            ("ACC-1004", "Test payer four", 10_000_000, "active"),
            ("ACC-1005", "Test payer five", 10_000_000, "active")]

LOCK = threading.Lock()          # reversals and reset
WRITE = threading.Lock()         # serialises short SQLite write transactions
_KEY_LOCKS, _GUARD = {}, threading.Lock()
def key_lock(merchant, key):
    """One lock per (merchant, Idempotency-Key): duplicates wait for each other, other payments do not."""
    with _GUARD:
        return _KEY_LOCKS.setdefault((merchant, key), threading.Lock())
SESSIONS = {}
ATTEMPTS = {}  # processor attempts per idempotency key (drives the simulated timeout)

def now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
def h(s): return hashlib.sha256(s.encode()).hexdigest()
def money(c): return f"{c / 100:.2f}"

def conn():
    c = sqlite3.connect(DB, timeout=10, isolation_level=None)
    c.row_factory = sqlite3.Row
    return c

def reset():
    if os.path.exists(DB): os.remove(DB)
    c = conn()
    c.executescript("""
    CREATE TABLE merchants(id TEXT PRIMARY KEY, name TEXT NOT NULL, api_key_hash TEXT NOT NULL, password_hash TEXT NOT NULL);
    CREATE TABLE accounts(id TEXT PRIMARY KEY, holder TEXT NOT NULL, balance_cents INTEGER NOT NULL, status TEXT NOT NULL);
    CREATE TABLE transactions(id TEXT PRIMARY KEY, merchant_id TEXT NOT NULL REFERENCES merchants(id), account_id TEXT NOT NULL REFERENCES accounts(id),
        amount_cents INTEGER NOT NULL, currency TEXT NOT NULL, status TEXT NOT NULL, decline_reason TEXT, reference TEXT NOT NULL,
        idempotency_key TEXT NOT NULL, description TEXT, created_at TEXT NOT NULL, reversed_at TEXT);
    CREATE TABLE ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, txn_id TEXT NOT NULL REFERENCES transactions(id), account_id TEXT NOT NULL,
        entry_type TEXT NOT NULL CHECK(entry_type IN ('DEBIT','CREDIT')), amount_cents INTEGER NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE idempotency(merchant_id TEXT NOT NULL, key TEXT NOT NULL, request_hash TEXT NOT NULL, status_code INTEGER, body TEXT,
        PRIMARY KEY(merchant_id, key));
    CREATE TABLE webhooks(merchant_id TEXT PRIMARY KEY, url TEXT NOT NULL);
    """)
    c.executemany("INSERT INTO merchants VALUES(?,?,?,?)", [(i, n, h(k), h(p)) for i, n, k, p in MERCHANTS])
    c.executemany("INSERT INTO accounts VALUES(?,?,?,?)", ACCOUNTS)
    c.close(); ATTEMPTS.clear(); SESSIONS.clear(); _KEY_LOCKS.clear()

def next_id(c):
    n = c.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] + 1
    return f"TXN-{n:06d}"

class ApiError(Exception):
    def __init__(self, status, code, message, extra=None):
        self.status, self.code, self.message, self.extra = status, code, message, extra or {}

def parse_amount(v):
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise ApiError(400, "INVALID_AMOUNT", "amount must be a number")
    try: d = Decimal(str(v))
    except InvalidOperation: raise ApiError(400, "INVALID_AMOUNT", "amount must be a number")
    if not d.is_finite(): raise ApiError(400, "INVALID_AMOUNT", "amount must be a number")
    if d.as_tuple().exponent < -2:
        if BUGGY:  # PLANTED DEFECT PAY-BUG-04: extra decimals are silently rounded instead of rejected
            d = d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        else:
            raise ApiError(400, "INVALID_AMOUNT", "amount can have at most 2 decimal places")
    if d < MIN_AMOUNT or d > MAX_AMOUNT:
        raise ApiError(400, "AMOUNT_OUT_OF_RANGE", f"amount must be between {MIN_AMOUNT} and {MAX_AMOUNT}")
    return int(d * 100)

def txn_json(r):
    return {"id": r["id"], "merchant_id": r["merchant_id"], "account_id": r["account_id"], "amount": money(r["amount_cents"]),
            "currency": r["currency"], "status": r["status"], "decline_reason": r["decline_reason"], "reference": r["reference"],
            "description": r["description"], "created_at": r["created_at"], "reversed_at": r["reversed_at"]}

def processor(key, reference):
    """Simulated processor. References starting with SLOW- make the first attempt per key exceed the timeout."""
    ATTEMPTS[key] = ATTEMPTS.get(key, 0) + 1
    if reference.startswith("SLOW-") and ATTEMPTS[key] == 1:
        time.sleep(PROCESSOR_TIMEOUT_S)
        return "timeout"
    return "ok"

def create_payment(merchant, body, key):
    """Returns (status_code, payload, replay)."""
    if not key or not re.fullmatch(r"[A-Za-z0-9._:-]{8,80}", key):
        raise ApiError(400, "IDEMPOTENCY_KEY_REQUIRED", "Idempotency-Key header (8-80 characters) is required")
    for f in ("account_id", "amount", "currency", "reference"):
        if f not in body or body[f] in (None, ""): raise ApiError(400, "MISSING_FIELD", f"{f} is required", {"field": f})
    cents = parse_amount(body["amount"])
    if body["currency"] not in CURRENCIES: raise ApiError(400, "INVALID_CURRENCY", "currency must be ETB or USD")
    ref = str(body["reference"])
    if not re.fullmatch(r"[A-Za-z0-9-]{3,40}", ref): raise ApiError(400, "INVALID_REFERENCE", "reference must be 3-40 letters, digits or dashes")
    rhash = h(json.dumps({"a": body["account_id"], "m": cents, "c": body["currency"], "r": ref}, sort_keys=True))
    c = conn()
    try:
        if BUGGY:
            # PLANTED DEFECT PAY-BUG-05: check-then-insert without a lock, so two concurrent requests
            # with the same key can both pass the check and both be charged.
            row = c.execute("SELECT * FROM idempotency WHERE merchant_id=? AND key=?", (merchant, key)).fetchone()
            if row and row["status_code"] not in (None, 504):
                if row["request_hash"] != rhash: raise ApiError(409, "IDEMPOTENCY_KEY_REUSED", "Idempotency-Key was used with a different request")
                return row["status_code"], json.loads(row["body"]), True
            time.sleep(0.05)
            return _process(c, merchant, body, key, cents, ref, rhash)
        with key_lock(merchant, key):
            row = c.execute("SELECT * FROM idempotency WHERE merchant_id=? AND key=?", (merchant, key)).fetchone()
            if row and row["status_code"] not in (None, 504):
                if row["request_hash"] != rhash: raise ApiError(409, "IDEMPOTENCY_KEY_REUSED", "Idempotency-Key was used with a different request")
                return row["status_code"], json.loads(row["body"]), True
            return _process(c, merchant, body, key, cents, ref, rhash)
    finally:
        c.close()

def _process(c, merchant, body, key, cents, ref, rhash):
    acc = c.execute("SELECT * FROM accounts WHERE id=?", (body["account_id"],)).fetchone()
    if not acc: raise ApiError(422, "ACCOUNT_NOT_FOUND", "account_id does not exist")
    status, reason, code = "APPROVED", None, 201
    if acc["status"] != "active": status, reason, code = "DECLINED", "ACCOUNT_BLOCKED", 402
    elif acc["balance_cents"] < cents: status, reason, code = "DECLINED", "INSUFFICIENT_FUNDS", 402
    early_debit = None
    if status == "APPROVED" and BUGGY:
        # PLANTED DEFECT PAY-BUG-01: the debit is written before the processor answers and is
        # not rolled back on timeout, so a retry after a timeout charges the payer twice.
        early_debit = now()
        with WRITE:
            c.execute("BEGIN IMMEDIATE")
            c.execute("UPDATE accounts SET balance_cents=balance_cents-? WHERE id=?", (cents, acc["id"]))
            c.execute("INSERT INTO ledger(txn_id,account_id,entry_type,amount_cents,created_at) VALUES(?,?,?,?,?)", ("PENDING-" + key, acc["id"], "DEBIT", cents, early_debit))
            c.execute("COMMIT")
    outcome = processor(key, ref) if status == "APPROVED" else "skipped"   # no DB lock held while waiting
    with WRITE:
        c.execute("BEGIN IMMEDIATE")
        tid, ts = next_id(c), now()
        if early_debit: c.execute("UPDATE ledger SET txn_id=? WHERE txn_id=?", (tid, "PENDING-" + key))
        if outcome == "timeout":
            c.execute("INSERT INTO transactions VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (tid, merchant, acc["id"], cents, body["currency"], "TIMEOUT", "PROCESSOR_TIMEOUT", ref, key, None, ts, None))
            payload = {"error": {"code": "PROCESSOR_TIMEOUT", "message": "The processor did not answer in time. Retry with the same Idempotency-Key."}, "transaction_id": tid, "status": "TIMEOUT"}
            c.execute("INSERT OR REPLACE INTO idempotency VALUES(?,?,?,?,?)", (merchant, key, rhash, 504, json.dumps(payload)))
            c.execute("COMMIT")
            return 504, payload, False
        if status == "APPROVED" and not BUGGY:
            row = c.execute("SELECT balance_cents FROM accounts WHERE id=?", (acc["id"],)).fetchone()
            if row["balance_cents"] < cents: status, reason, code = "DECLINED", "INSUFFICIENT_FUNDS", 402
            else:
                c.execute("UPDATE accounts SET balance_cents=balance_cents-? WHERE id=?", (cents, acc["id"]))
                c.execute("INSERT INTO ledger(txn_id,account_id,entry_type,amount_cents,created_at) VALUES(?,?,?,?,?)", (tid, acc["id"], "DEBIT", cents, ts))
        c.execute("INSERT INTO transactions VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (tid, merchant, acc["id"], cents, body["currency"], status, reason, ref, key, body.get("description"), ts, None))
        payload = txn_json(c.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone())
        c.execute("INSERT OR REPLACE INTO idempotency VALUES(?,?,?,?,?)", (merchant, key, rhash, code, json.dumps(payload)))
        c.execute("COMMIT")
    return code, payload, False

def get_txn(c, merchant, tid):
    if not re.fullmatch(r"TXN-\d{6}", tid): raise ApiError(400, "INVALID_TRANSACTION_ID", "transaction id must look like TXN-000001")
    if BUGGY:  # PLANTED DEFECT PAY-BUG-02: no ownership check, any merchant can read any transaction
        r = c.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone()
    else:
        r = c.execute("SELECT * FROM transactions WHERE id=? AND merchant_id=?", (tid, merchant)).fetchone()
    if not r: raise ApiError(404, "TRANSACTION_NOT_FOUND", "transaction not found")
    return r

def reverse(merchant, tid):
    c = conn()
    try:
        with LOCK:
            r = get_txn(c, merchant, tid)
            if r["merchant_id"] != merchant: raise ApiError(404, "TRANSACTION_NOT_FOUND", "transaction not found")
            if r["status"] == "REVERSED": raise ApiError(409, "ALREADY_REVERSED", "transaction is already reversed")
            if r["status"] != "APPROVED": raise ApiError(409, "NOT_REVERSIBLE", f"only APPROVED transactions can be reversed (status {r['status']})")
            ts = now()
            with WRITE:
                c.execute("BEGIN IMMEDIATE")
                c.execute("UPDATE transactions SET status='REVERSED', reversed_at=? WHERE id=?", (ts, tid))
                c.execute("UPDATE accounts SET balance_cents=balance_cents+? WHERE id=?", (r["amount_cents"], r["account_id"]))
                c.execute("INSERT INTO ledger(txn_id,account_id,entry_type,amount_cents,created_at) VALUES(?,?,?,?,?)", (tid, r["account_id"], "CREDIT", r["amount_cents"], ts))
                c.execute("COMMIT")
            return txn_json(c.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone())
    finally:
        c.close()

def reconciliation(merchant, day):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day or ""): raise ApiError(400, "INVALID_DATE", "date must be YYYY-MM-DD")
    c = conn()
    q = lambda sql: c.execute(sql, (merchant, day + "%")).fetchone()
    gross = q("SELECT COUNT(*), COALESCE(SUM(amount_cents),0) FROM transactions WHERE merchant_id=? AND created_at LIKE ? AND status IN ('APPROVED','REVERSED')")
    rev = q("SELECT COUNT(*), COALESCE(SUM(amount_cents),0) FROM transactions WHERE merchant_id=? AND created_at LIKE ? AND status='REVERSED'")
    dec = q("SELECT COUNT(*) FROM transactions WHERE merchant_id=? AND created_at LIKE ? AND status='DECLINED'")
    c.close()
    net = gross[1] if BUGGY else gross[1] - rev[1]  # PLANTED DEFECT PAY-BUG-03 (1.0): reversals not subtracted
    return {"merchant_id": merchant, "date": day, "approved_count": gross[0], "gross_approved": money(gross[1]),
            "reversed_count": rev[0], "reversed_total": money(rev[1]), "declined_count": dec[0], "net_settlement": money(net)}

# ------------------------------------------------------------------------------------------- HTTP
PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · PaySim console</title><style>body{{font:15px/1.5 system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#1b2236}}
h1{{font-size:22px}}label{{display:block;margin:10px 0 4px;font-weight:600}}input,select{{font:inherit;padding:8px;width:100%;max-width:340px;box-sizing:border-box}}
button{{font:inherit;padding:8px 16px;margin-top:12px;background:#232f4b;color:#fff;border:0;border-radius:4px;cursor:pointer}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #dde2ec;padding:6px;text-align:left}}
.banner{{background:#fff1c7;padding:6px 10px;font-size:13px}}.error{{color:#b42318;font-weight:600}}.ok{{color:#1f7a45;font-weight:600}}</style></head>
<body><p class="banner">PaySim {version}: a fictional payment simulator for QA practice. No real money or accounts.</p>{body}</body></html>"""

class Handler(BaseHTTPRequestHandler):
    server_version = "PaySim"
    def log_message(self, *a): pass

    def send(self, status, payload=None, headers=None, raw=None, ctype="application/json"):
        data = raw.encode() if raw is not None else (json.dumps(payload).encode() if payload is not None else b"")
        self.send_response(status)
        if data or ctype != "application/json": self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Sim-Version", VERSION)
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(data)

    def page(self, status, title, body, headers=None):
        self.send(status, raw=PAGE.format(title=html.escape(title), body=body, version=VERSION), headers=headers, ctype="text/html")

    def body_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        if not raw: return {}
        try:
            v = json.loads(raw)
        except ValueError:
            raise ApiError(400, "INVALID_JSON", "request body must be valid JSON")
        if not isinstance(v, dict): raise ApiError(400, "INVALID_JSON", "request body must be a JSON object")
        return v

    def form(self):
        n = int(self.headers.get("Content-Length") or 0)
        return {k: v[0] for k, v in parse_qs(self.rfile.read(n).decode()).items()}

    def merchant(self):
        key = self.headers.get("X-API-Key")
        if not key: raise ApiError(401, "UNAUTHENTICATED", "X-API-Key header is required")
        c = conn(); r = c.execute("SELECT id FROM merchants WHERE api_key_hash=?", (h(key),)).fetchone(); c.close()
        if not r: raise ApiError(401, "UNAUTHENTICATED", "invalid API key")
        return r["id"]

    def session(self):
        ck = SimpleCookie(self.headers.get("Cookie") or "")
        return SESSIONS.get(ck["sid"].value) if "sid" in ck else None

    def handle_any(self, method):
        u = urlparse(self.path); path = u.path.rstrip("/") or "/"; qs = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if path.startswith("/console") or path == "/": return self.console(method, path)
            if path == "/health" and method == "GET": return self.send(200, {"status": "ok", "version": VERSION})
            if path == "/__reset" and method == "POST":
                if os.environ.get("SIM_TEST_MODE") != "1": raise ApiError(404, "NOT_FOUND", "not found")
                with LOCK: reset()
                return self.send(200, {"reset": True})
            if path == "/__ledger" and method == "GET":  # test-support endpoint, only in test mode
                if os.environ.get("SIM_TEST_MODE") != "1": raise ApiError(404, "NOT_FOUND", "not found")
                c = conn()
                rows = c.execute("SELECT l.txn_id, l.account_id, l.entry_type, l.amount_cents, t.status FROM ledger l JOIN transactions t ON t.id=l.txn_id WHERE t.reference=? ORDER BY l.id", (qs.get("reference", ""),)).fetchall()
                c.close(); return self.send(200, {"entries": [dict(r) for r in rows]})
            if not path.startswith("/api/"): raise ApiError(404, "NOT_FOUND", "not found")
            m = self.merchant()
            if path == "/api/payments" and method == "POST":
                code, payload, replay = create_payment(m, self.body_json(), self.headers.get("Idempotency-Key"))
                return self.send(code, payload, {"Idempotent-Replay": "true"} if replay else None)
            if path == "/api/payments" and method == "GET":
                c = conn()
                rows = c.execute("SELECT * FROM transactions WHERE merchant_id=? AND (? IS NULL OR reference=?) ORDER BY id", (m, qs.get("reference"), qs.get("reference"))).fetchall()
                c.close(); return self.send(200, {"data": [txn_json(r) for r in rows], "count": len(rows)})
            mt = re.fullmatch(r"/api/payments/([^/]+)(/reversal)?", path)
            if mt:
                tid, rev = mt.group(1), mt.group(2)
                if rev and method == "POST": return self.send(200, reverse(m, tid))
                if rev: raise ApiError(405, "METHOD_NOT_ALLOWED", "use POST for reversals")
                if method == "GET":
                    c = conn(); r = get_txn(c, m, tid); c.close(); return self.send(200, txn_json(r))
                if method == "PATCH":
                    b = self.body_json()
                    if set(b) - {"description"}: raise ApiError(400, "IMMUTABLE_FIELD", "only description can be changed; amount, account and status are immutable")
                    d = str(b.get("description", ""))
                    if len(d) > 140: raise ApiError(400, "INVALID_DESCRIPTION", "description is limited to 140 characters")
                    c = conn(); r = get_txn(c, m, tid)
                    if r["merchant_id"] != m: raise ApiError(404, "TRANSACTION_NOT_FOUND", "transaction not found")
                    c.execute("UPDATE transactions SET description=? WHERE id=?", (d, tid))
                    r = c.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone(); c.close(); return self.send(200, txn_json(r))
                if method == "DELETE": raise ApiError(405, "METHOD_NOT_ALLOWED", "transactions cannot be deleted; use POST /reversal")
            if path == "/api/merchants/me/webhook":
                c = conn()
                try:
                    if method == "PUT":
                        url = str(self.body_json().get("url", ""))
                        if not re.fullmatch(r"https://[^\s/$.?#].[^\s]*", url): raise ApiError(400, "INVALID_URL", "url must be an https URL")
                        c.execute("INSERT OR REPLACE INTO webhooks VALUES(?,?)", (m, url)); return self.send(200, {"merchant_id": m, "url": url})
                    if method == "GET":
                        r = c.execute("SELECT url FROM webhooks WHERE merchant_id=?", (m,)).fetchone()
                        if not r: raise ApiError(404, "WEBHOOK_NOT_SET", "no webhook configured")
                        return self.send(200, {"merchant_id": m, "url": r["url"]})
                    if method == "DELETE":
                        c.execute("DELETE FROM webhooks WHERE merchant_id=?", (m,)); return self.send(204)
                finally:
                    c.close()
            if path == "/api/reconciliation" and method == "GET": return self.send(200, reconciliation(m, qs.get("date")))
            raise ApiError(404, "NOT_FOUND", "not found")
        except ApiError as e:
            self.send(e.status, {"error": {"code": e.code, "message": e.message, **e.extra}})
        except Exception:  # never leak a stack trace to the client
            self.send(500, {"error": {"code": "INTERNAL_ERROR", "message": "unexpected server error"}})

    # --------------------------------------------------------------- console (server-rendered HTML)
    def console(self, method, path):
        s = self.session()
        if path in ("/", "/console") and method == "GET":
            if s: return self.send(303, headers={"Location": "/console/payments"})
            return self.login_page()
        if path == "/console/login" and method == "POST":
            f = self.form(); c = conn()
            r = c.execute("SELECT id FROM merchants WHERE id=? AND password_hash=?", (f.get("merchant_id", ""), h(f.get("password", "")))).fetchone(); c.close()
            if not r: return self.login_page("Merchant ID or password is incorrect.", 401)
            sid = secrets.token_urlsafe(24); SESSIONS[sid] = r["id"]
            return self.send(303, headers={"Location": "/console/payments", "Set-Cookie": f"sid={sid}; HttpOnly; SameSite=Lax; Path=/"})
        if not s: return self.send(303, headers={"Location": "/console"})
        if path == "/console/logout" and method == "POST":
            SESSIONS.pop(SimpleCookie(self.headers.get("Cookie"))["sid"].value, None)
            return self.send(303, headers={"Location": "/console", "Set-Cookie": "sid=; Max-Age=0; Path=/"})
        if path == "/console/payments" and method == "GET":
            c = conn(); rows = c.execute("SELECT * FROM transactions WHERE merchant_id=? ORDER BY id DESC", (s,)).fetchall(); c.close()
            tr = "".join(f"<tr><td><a href='/console/payments/{r['id']}'>{r['id']}</a></td><td>{html.escape(r['reference'])}</td><td>{money(r['amount_cents'])} {r['currency']}</td><td data-status>{r['status']}</td></tr>" for r in rows)
            body = f"""<h1>Payments · {s}</h1><form method="post" action="/console/logout"><button type="submit">Sign out</button></form>
<h2>New payment</h2><form method="post" action="/console/pay"><input type="hidden" name="key" value="{uuid.uuid4()}">
<label for="account">Payer account</label><select id="account" name="account_id">{''.join(f'<option>{a[0]}</option>' for a in ACCOUNTS)}</select>
<label for="amount">Amount</label><input id="amount" name="amount" inputmode="decimal" required>
<label for="currency">Currency</label><select id="currency" name="currency"><option>ETB</option><option>USD</option></select>
<label for="reference">Order reference</label><input id="reference" name="reference" required>
<button type="submit">Pay</button></form>
<h2>History</h2><table><thead><tr><th>ID</th><th>Reference</th><th>Amount</th><th>Status</th></tr></thead><tbody>{tr or '<tr><td colspan=4>No payments yet</td></tr>'}</tbody></table>"""
            return self.page(200, "Payments", body)
        if path == "/console/pay" and method == "POST":
            f = self.form()
            try:
                code, p, _ = create_payment(s, {"account_id": f.get("account_id"), "amount": f.get("amount"), "currency": f.get("currency"), "reference": f.get("reference")}, f.get("key"))
            except ApiError as e:
                return self.page(e.status, "Payment failed", f"<h1>Payment failed</h1><p class='error' role='alert'>{html.escape(e.message)}</p><p><a href='/console/payments'>Back to payments</a></p>")
            tid = p.get("id") or p.get("transaction_id")
            return self.send(303, headers={"Location": f"/console/payments/{tid}"})
        mt = re.fullmatch(r"/console/payments/(TXN-\d{6})(/reverse)?", path)
        if mt:
            c = conn()
            try:
                if mt.group(2) and method == "POST":
                    try: reverse(s, mt.group(1))
                    except ApiError as e: return self.page(e.status, "Reversal failed", f"<h1>Reversal failed</h1><p class='error' role='alert'>{html.escape(e.message)}</p>")
                    return self.send(303, headers={"Location": f"/console/payments/{mt.group(1)}"})
                r = c.execute("SELECT * FROM transactions WHERE id=? AND merchant_id=?", (mt.group(1), s)).fetchone()
                if not r: return self.page(404, "Not found", "<h1>Payment not found</h1><p><a href='/console/payments'>Back</a></p>")
                cls = "ok" if r["status"] == "APPROVED" else "error"
                rev = f"<form method='post' action='/console/payments/{r['id']}/reverse'><button type='submit'>Reverse payment</button></form>" if r["status"] == "APPROVED" else ""
                body = f"""<h1>Receipt {r['id']}</h1><p class="{cls}" role="status" data-testid="status">{r['status']}{(' · ' + r['decline_reason']) if r['decline_reason'] else ''}</p>
<table><tbody><tr><th>Reference</th><td>{html.escape(r['reference'])}</td></tr><tr><th>Amount</th><td data-testid="amount">{money(r['amount_cents'])} {r['currency']}</td></tr>
<tr><th>Payer</th><td>{r['account_id']}</td></tr><tr><th>Created</th><td>{r['created_at']}</td></tr></tbody></table>{rev}<p><a href="/console/payments">Back to payments</a></p>"""
                return self.page(200, f"Receipt {r['id']}", body)
            finally:
                c.close()
        return self.page(404, "Not found", "<h1>Not found</h1>")

    def login_page(self, error="", status=200):
        err = f"<p class='error' role='alert'>{html.escape(error)}</p>" if error else ""
        self.page(status, "Sign in", f"""<h1>Merchant console sign-in</h1>{err}<form method="post" action="/console/login">
<label for="merchant_id">Merchant ID</label><input id="merchant_id" name="merchant_id" autocomplete="username" required>
<label for="password">Password</label><input id="password" name="password" type="password" autocomplete="current-password" required>
<button type="submit">Sign in</button></form>""")

    def do_GET(self): self.handle_any("GET")
    def do_POST(self): self.handle_any("POST")
    def do_PUT(self): self.handle_any("PUT")
    def do_PATCH(self): self.handle_any("PATCH")
    def do_DELETE(self): self.handle_any("DELETE")

if __name__ == "__main__":
    reset()
    print(f"PaySim {VERSION} on http://127.0.0.1:{PORT} (db {DB})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
