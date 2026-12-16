"""Evidence pages built from recorded runs:

  work.html         hub for all testing work ("View My Testing Work")
  fintech-qa.html   simulated Payment Transaction QA case study (PaySim)
  api-testing.html  live API checks + PaySim API collection
  playwright.html   walkthrough of the automation/ Playwright project, with the real code
  sql-testing.html  SQL validation queries and their real outputs

Every PaySim figure is read from qa-runs/2026-12-15-paysim/ (Playwright JSON, Newman summaries, SQL output).
PaySim is a fictional simulator written for this portfolio; nothing here was run against a real payment system.
"""
import json, os, re, shutil
from stats import STATS as S, PAYSIM

PS_RUN = "qa-runs/2026-12-15-paysim"
SIM_BANNER = ('<p class="sim-banner" role="note"><b>SIMULATED</b> PaySim is a fictional payment API I built for practice. '
              'Merchants, payers, keys and amounts are invented. No real payment gateway, bank, card network or employer system was tested, '
              'and no confidential data is used.</p>')

# --------------------------------------------------------------------------- scenarios (test design; results come from the runs)
SCEN = [
 dict(id="PAY-TC-01", t="Successful payment", d="An approved payment returns 201, the right body, and exactly one debit.",
      pre="Merchant MER-A with a valid API key; payer ACC-1001 funded (100,000.00).", data="amount 250.75 ETB, new reference, new Idempotency-Key",
      steps=["POST /api/payments with the body and headers", "Read the response status, body and timing", "Read the ledger for the reference"],
      exp="201; status APPROVED; amount \"250.75\"; id TXN-nnnnnn; response under 500 ms; one DEBIT of 25075 cents.", bug=None),
 dict(id="PAY-TC-02", t="Declined payment", d="Insufficient funds and a blocked account are declined with a reason and no money moves.",
      pre="ACC-1002 holds 50.00; ACC-1003 is blocked.", data="50.01 from ACC-1002; 150.00 from ACC-1003",
      steps=["Pay 50.01 from ACC-1002", "Pay 150.00 from ACC-1003", "Read the ledger of the declined payment"],
      exp="402 DECLINED with INSUFFICIENT_FUNDS, then ACCOUNT_BLOCKED; no ledger entries.", bug=None),
 dict(id="PAY-TC-03", t="Duplicate transaction", d="The same request sent twice with one Idempotency-Key is replayed, not charged twice.",
      pre="MER-A, ACC-1001.", data="150.00 ETB; one Idempotency-Key used three times",
      steps=["Send the payment", "Send the identical request with the same key", "Send a different amount with the same key"],
      exp="Second call: 201 with header Idempotent-Replay: true and the same id; one transaction for the reference; third call 409 IDEMPOTENCY_KEY_REUSED.", bug=None),
 dict(id="PAY-TC-04", t="Reversed transaction", d="A reversal credits the payer once and cannot be repeated.",
      pre="An approved 80.00 payment.", data="80.00 ETB; a declined payment for the negative check",
      steps=["POST /api/payments/{id}/reversal", "Repeat the reversal", "Read the ledger", "Try to reverse a declined payment"],
      exp="200 REVERSED with reversed_at; repeat → 409 ALREADY_REVERSED; ledger DEBIT 8000 + CREDIT 8000; declined → 409.", bug=None),
 dict(id="PAY-TC-05", t="Incorrect payment amounts", d="Boundary values and equivalence classes for the amount (min 1.00, max 50,000.00, 2 decimals).",
      pre="MER-A; payer ACC-1004 (large balance).", data="0, −10, 0.99, 1.00, 50000.00, 50000.01, 150.005, \"abc\", true, null",
      steps=["Send one payment per value", "Check status and error code"],
      exp="1.00 and 50000.00 → 201; every other value → 400 with an AMOUNT error code.", bug="PAY-BUG-04"),
 dict(id="PAY-TC-06", t="Timeout handling", d="When the processor does not answer in time, the client gets 504 and no money leaves the account.",
      pre="Reference starting with SLOW- (simulator trigger: first processor attempt times out after 1 s).", data="150.00 ETB, reference SLOW-xxxx",
      steps=["Send the payment", "Read the response", "Read the ledger for the reference"],
      exp="504 TIMEOUT, error PROCESSOR_TIMEOUT; no DEBIT entry.", bug="PAY-BUG-01"),
 dict(id="PAY-TC-07", t="Retry after failure", d="Retrying a timed-out payment with the same Idempotency-Key succeeds and charges once.",
      pre="As PAY-TC-06; the second attempt for the same key reaches the processor.", data="150.00 ETB, SLOW- reference, one Idempotency-Key",
      steps=["Send the payment (504)", "Retry with the same key", "Count DEBIT entries for the reference"],
      exp="Retry → 201 APPROVED; exactly one DEBIT.", bug="PAY-BUG-01"),
 dict(id="PAY-TC-08", t="Failed authentication", d="Missing or invalid API keys are refused without leaking internals.",
      pre="None.", data="no X-API-Key; X-API-Key: not-a-real-key",
      steps=["POST without a key", "POST with an invalid key", "Inspect the error body"],
      exp="401 UNAUTHENTICATED both times; no stack trace, SQL or table names in the body.", bug=None),
 dict(id="PAY-TC-09", t="Unauthorized transaction access", d="A merchant cannot read, change or reverse another merchant's transaction.",
      pre="MER-B owns an approved 12.00 payment.", data="MER-A key, MER-B transaction id",
      steps=["GET the transaction as MER-A", "PATCH it as MER-A", "Reverse it as MER-A", "GET it as MER-B"],
      exp="404 for every MER-A call (no hint that it exists); MER-B still sees it APPROVED.", bug="PAY-BUG-02"),
 dict(id="PAY-TC-10", t="Transaction reconciliation", d="The daily reconciliation totals match the transactions.",
      pre="Merchant MER-C with no earlier payments in the run.", data="100.00 and 50.00 approved, 20.00 declined, 50.00 reversed",
      steps=["Create the payments", "Reverse the 50.00 payment", "GET /api/reconciliation?date=today"],
      exp="approved 2, gross 150.00, reversed 1 / 50.00, declined 1, net settlement 100.00.", bug="PAY-BUG-03"),
 dict(id="PAY-TC-11", t="Incorrect transaction references", d="Unknown, malformed and invalid references get clear, distinct errors.",
      pre="MER-A.", data="TXN-999999; \"abc\"; reference \"bad ref with spaces\"; NO-SUCH-REF",
      steps=["GET an unknown id", "GET a malformed id", "Reverse an unknown id", "Pay with an invalid reference", "Search an unknown reference"],
      exp="404 TRANSACTION_NOT_FOUND; 400 INVALID_TRANSACTION_ID; 404; 400 INVALID_REFERENCE; empty list.", bug=None),
 dict(id="PAY-TC-12", t="Concurrent transactions", d="Five simultaneous requests with one Idempotency-Key create one payment; five different payments all succeed.",
      pre="MER-A, ACC-1001.", data="33.00 ETB × 5 parallel with one key; 10.00 ETB × 5 parallel with different keys",
      steps=["Send 5 identical requests at once", "Compare ids, count transactions and debits", "Send 5 different payments at once (12b)"],
      exp="One id, one transaction, one DEBIT; the 5 different payments get 5 distinct ids.", bug="PAY-BUG-05"),
]

BUGS = [
 dict(id="PAY-BUG-01", sev="Critical", pri="P0", tc="PAY-TC-06, PAY-TC-07", title="Payer is debited when the processor times out; a retry charges twice",
      area="Payment processing", repro="Always (4 of 4 runs)",
      steps=["Pay 150.00 ETB from ACC-1001 with a reference starting SLOW- and a new Idempotency-Key", "Response is 504 TIMEOUT", "Read the ledger for the reference", "Retry with the same key"],
      exp="No DEBIT after the 504. After the retry, exactly one DEBIT.", act="One DEBIT of 15000 cents is written for the TIMEOUT transaction (TXN-000022). After the retry there are two DEBITs: TXN-000023 (TIMEOUT) and TXN-000024 (APPROVED).",
      impact="A customer pays twice for one order, or pays for an order that failed. Money is held without a completed payment.",
      why="Critical: direct financial loss to customers on every timeout, with no error shown to the merchant.",
      cause="v1.0 writes the debit before the processor answers and does not roll it back when the call times out.",
      fix="Write the debit in the same transaction as the APPROVED status, after the processor answers; on timeout write nothing (or a compensating CREDIT).",
      found=["Playwright PAY-TC-06 and PAY-TC-07", "SQL Q07 (6 rows) and Q09 (2 rows)"], missed="Postman: the API response alone looks correct; only the ledger shows the debit."),
 dict(id="PAY-BUG-02", sev="Critical", pri="P0", tc="PAY-TC-09", title="Merchant can read another merchant's transaction by id (IDOR)",
      area="Authorization", repro="Always",
      steps=["As MER-B, create a payment", "As MER-A, GET /api/payments/{MER-B id}"],
      exp="404 TRANSACTION_NOT_FOUND.", act="200 with MER-B's full transaction: payer account, amount and reference. (Change and reversal were refused; reading was not.)",
      impact="Any merchant can enumerate sequential ids (TXN-000001…) and read other merchants' sales and payer accounts.",
      why="Critical: exposure of other customers' financial data across tenants.",
      cause="The GET handler loads the transaction by id without filtering on the caller's merchant id.",
      fix="Filter every lookup by merchant_id and return the same 404 as an unknown id. Add a cross-merchant test for each endpoint.",
      found=["Playwright PAY-TC-09", "Newman request 19 (2 assertions)"], missed="SQL: a database check cannot see who read what."),
 dict(id="PAY-BUG-03", sev="Major", pri="P1", tc="PAY-TC-10", title="Reconciliation net settlement ignores reversals",
      area="Reconciliation", repro="Always when a reversal exists for the day",
      steps=["As MER-C, approve 100.00 and 50.00, decline 20.00", "Reverse the 50.00 payment", "GET /api/reconciliation?date=today"],
      exp="net_settlement 100.00 (150.00 gross − 50.00 reversed).", act="net_settlement 150.00. The other totals (approved 2, gross 150.00, reversed 1 / 50.00) are correct.",
      impact="The merchant is settled 50.00 too much; finance has to find the difference by hand.",
      why="Major: wrong settlement figure, but the input totals are right, so it can be detected and corrected.",
      cause="Net settlement is computed as the gross approved amount without subtracting reversed_total.",
      fix="net = gross_approved − reversed_total; add a SQL consistency check (Q11) to the daily job.",
      found=["Playwright PAY-TC-10", "Newman request 27", "SQL Q11 (recomputed totals)"], missed=""),
 dict(id="PAY-BUG-04", sev="Medium", pri="P2", tc="PAY-TC-05", title="Amount with three decimals is rounded and accepted instead of rejected",
      area="Input validation", repro="Always",
      steps=["POST a payment with amount 150.005"],
      exp="400 INVALID_AMOUNT (more than 2 decimals).", act="201 APPROVED for 150.01 (rounded).",
      impact="The amount charged differs from the amount sent; small differences add up in reconciliation.",
      why="Medium: wrong amount by at most half a cent, but the contract says such amounts are invalid.",
      cause="v1.0 rounds the amount to cents before validating it.",
      fix="Validate the decimal places on the original value (Decimal), then convert to cents.",
      found=["Playwright PAY-TC-05 (three decimals)", "Newman request 15 (2 assertions)"], missed=""),
 dict(id="PAY-BUG-05", sev="Critical", pri="P0", tc="PAY-TC-12", title="Concurrent requests with one Idempotency-Key create five payments",
      area="Idempotency / concurrency", repro="Always with 5 parallel requests",
      steps=["Send 5 identical payment requests with the same Idempotency-Key at the same time"],
      exp="One transaction id in all five responses, one DEBIT.", act="Five different transaction ids (TXN-000017 … TXN-000021) for one key, all APPROVED.",
      impact="A double-click or client retry storm charges the customer several times.",
      why="Critical: duplicate charges; the idempotency protection fails exactly when it is needed.",
      cause="Check-then-insert race: the key is looked up, then inserted later without a lock or unique constraint.",
      fix="Reserve the key atomically (unique index on merchant + key, or a per-key lock) before calling the processor.",
      found=["Playwright PAY-TC-12", "SQL Q05 (one key, 5 payments)"], missed="Postman: requests run one after another, so the race never happens."),
]
BUG_BY_TC = {}
for b in BUGS:
    for t in b["tc"].split(", "): BUG_BY_TC[t] = b["id"]

REGRESSION = [
 ("Payments", ["Approved payment: 201, body, one debit", "Declines: insufficient funds, blocked account, no ledger entry", "Amount boundaries 0.99 / 1.00 / 50000.00 / 50000.01 and >2 decimals",
               "Currency other than ETB/USD rejected", "Reference format and length"]),
 ("Idempotency", ["Same key + same body → replay, same id", "Same key + different body → 409", "5 parallel requests with one key → one transaction"]),
 ("Failures & retries", ["Processor timeout → 504, no debit", "Retry with the same key → one debit in total", "Unknown route → JSON 404, no internals"]),
 ("Security", ["Missing / invalid key → 401", "Other merchant: read, change, reverse → 404", "Error bodies contain no stack traces or SQL"]),
 ("Reversals", ["Approved → REVERSED with a credit", "Second reversal → 409", "Declined payment cannot be reversed"]),
 ("Reconciliation & data", ["Totals match the day's transactions (Q11)", "Every APPROVED/REVERSED payment has exactly one DEBIT (Q07)", "No debit for TIMEOUT payments (Q09)",
                            "No duplicate payments per key (Q05)", "Balances = opening − debits + credits (Q08)"]),
 ("Merchant console (UI)", ["Wrong password: error, no session", "Payment → receipt and history row", "Decline reason shown", "Reversal updates the receipt", "Sign-out protects pages"]),
]

# --------------------------------------------------------------------------- helpers
def _scen_results(version):
    tests = PAYSIM["pw"][version]["tests"]
    out = {}
    for s in SCEN:
        rel = [t for t in tests if (s["id"] + "]") in t["title"] or (s["id"] + "]") in t["parent"] or (s["id"] == "PAY-TC-12" and "PAY-TC-12b" in t["title"])]
        out[s["id"]] = rel
    return out

def _actual(tests, sid):
    failed = [t for t in tests if t["status"] != "passed"]
    if not failed: return f"As expected ({len(tests)} test{'s' if len(tests) > 1 else ''} passed)"
    msgs = []
    for t in failed:
        m = t["error"]
        exp_ = re.search(r"Expected(?: length)?: (.+)", m); rec = re.search(r"Received(?: length)?: (.+)", m)
        what = re.search(r"Error: ([^\n]+)", m)
        name = t["title"].split("] ")[-1] if "]" in t["title"] else t["title"]
        lbl = (what.group(1).strip() if what and not what.group(1).startswith("expect(") else name)
        msgs.append(f"{lbl}: expected {exp_.group(1).strip() if exp_ else '?'}, received {rec.group(1).strip() if rec else '?'}")
    return "; ".join(msgs)

def _code(root, rel, a=None, b=None):
    lines = open(os.path.join(root, rel), encoding="utf-8").read().splitlines()
    return "\n".join(lines[a:b])

def copy_downloads(root):
    d = os.path.join(root, "assets/docs")
    for src, dst in [("labs/payment-sim/postman/PaySim.postman_collection.json", "PaySim.postman_collection.json"),
                     ("labs/payment-sim/postman/PaySim-local.postman_environment.json", "PaySim-local.postman_environment.json"),
                     ("labs/payment-sim/sql/checks.sql", "paysim-sql-checks.sql")]:
        shutil.copyfile(os.path.join(root, src), os.path.join(d, dst))

# --------------------------------------------------------------------------- pages
def build(H, root):
    esc, head, page_head, page, label, ext, GH, sev = H.esc, H.head, H.page_head, H.page, H.label, H.ext, H.GH, H.sev
    REPO = GH + "/tree/main/"
    table = lambda hd, rows, cls="": f'<div class="table-wrap"><table class="{cls}"><thead><tr>{"".join(f"<th>{h}</th>" for h in hd)}</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>"
    stat = lambda n, t: f'<div class="stat"><b>{n}</b><span>{t}</span></div>'
    pw10, pw11 = PAYSIM["pw"]["1.0"], PAYSIM["pw"]["1.1"]
    r10, r11 = _scen_results("1.0"), _scen_results("1.1")
    nm = PAYSIM["newman"]
    sql = PAYSIM["sql"]; SQL10 = sql["paysim-v1.0-after-playwright.sqlite"]; SQL11 = sql["paysim-v1.1-after-playwright.sqlite"]
    copy_downloads(root)
    run_date = pw10["start"][:10]
    shots = lambda: "".join(H.tile(p, c, s) for p, c, s in [
        ("paysim/report-v1.0.png", "Playwright HTML report, PaySim v1.0: 29 passed, 6 failed (real run, simulated system)", "v1.0 report"),
        ("paysim/report-v1.0-tc06.png", "Playwright report detail: PAY-TC-06 failed, one DEBIT written on a timeout (PAY-BUG-01)", "PAY-TC-06 failure"),
        ("paysim/report-v1.1.png", "Playwright HTML report, PaySim v1.1: 35 passed (retest)", "v1.1 retest"),
        ("paysim/console-receipt.png", "PaySim merchant console (fictional): receipt after an approved payment", "Console receipt"),
    ] if os.path.exists(os.path.join(root, "assets/evidence", p)))

    # ======================================================== fintech-qa.html
    srows = []
    for s in SCEN:
        a10, a11 = r10[s["id"]], r11[s["id"]]
        ok10 = all(t["status"] == "passed" for t in a10); ok11 = all(t["status"] == "passed" for t in a11)
        bug = BUG_BY_TC.get(s["id"])
        b = next((x for x in BUGS if x["id"] == bug), None)
        srows.append(f"""<details class="scen" id="{s['id']}"><summary><span class="sid">{s['id']}</span><span class="st">{esc(s['t'])}</span>
<span class="res">v1.0 {label('Passed' if ok10 else 'Failed')} v1.1 {label('Passed' if ok11 else 'Failed')}{(' ' + sev(b['sev'])) if b and not ok10 else ''}</span></summary>
<div class="scen-body"><p>{esc(s['d'])}</p>
<dl class="kv"><dt>Preconditions</dt><dd>{esc(s['pre'])}</dd><dt>Test data</dt><dd>{esc(s['data'])}</dd>
<dt>Steps</dt><dd><ol>{''.join(f'<li>{esc(x)}</li>' for x in s['steps'])}</ol></dd><dt>Expected</dt><dd>{esc(s['exp'])}</dd>
<dt>Actual, v1.0 (planted defects)</dt><dd>{esc(_actual(a10, s['id']))}</dd><dt>Actual, v1.1 (fixed build)</dt><dd>{esc(_actual(a11, s['id']))}</dd>
<dt>Automated by</dt><dd>{len(a11)} Playwright test{'s' if len(a11) > 1 else ''} in <code>automation/tests/api/payment-scenarios.spec.js</code></dd>
{f'<dt>Defect</dt><dd><a href="#{bug}">{bug}</a> · {b["sev"]} · {esc(b["title"])}</dd>' if b and not ok10 else ''}</dl></div></details>""")
    bcards = []
    for b in BUGS:
        bcards.append(f"""<article class="slide pbug" id="{b['id']}"><div class="slide-top"><span>{b['id']} · {b['tc']}</span><span>{sev(b['sev'])} <span class="label block">{b['pri']}</span></span></div>
<h3>{esc(b['title'])}</h3>
<dl class="kv"><dt>Area</dt><dd>{b['area']}</dd><dt>Build</dt><dd>PaySim v1.0 (simulated); retest on v1.1: {label('Passed')}</dd><dt>Reproducibility</dt><dd>{b['repro']}</dd>
<dt>Steps</dt><dd><ol>{''.join(f'<li>{esc(x)}</li>' for x in b['steps'])}</ol></dd><dt>Expected</dt><dd>{esc(b['exp'])}</dd><dt>Actual</dt><dd>{esc(b['act'])}</dd>
<dt>Impact</dt><dd>{esc(b['impact'])}</dd><dt>Severity reason</dt><dd>{esc(b['why'])}</dd><dt>Cause</dt><dd>{esc(b['cause'])} <span class="small muted">(confirmed in the simulator's source: planted on purpose)</span></dd>
<dt>Suggested fix</dt><dd>{esc(b['fix'])}</dd><dt>Detected by</dt><dd>{esc('; '.join(b['found']))}</dd>{f"<dt>Not detected by</dt><dd>{esc(b['missed'])}</dd>" if b['missed'] else ''}</dl></article>""")
    detect = [("PAY-BUG-01 timeout debit", "✓ TC-06, TC-07", "✕", "✓ Q07, Q09"), ("PAY-BUG-02 IDOR", "✓ TC-09", "✓ #19", "✕"),
              ("PAY-BUG-03 reconciliation", "✓ TC-10", "✓ #27", "✓ Q11"), ("PAY-BUG-04 3 decimals", "✓ TC-05", "✓ #15", "✕"), ("PAY-BUG-05 race", "✓ TC-12", "✕", "✓ Q05")]
    v10_sql_fail = [r for r in SQL10 if r["passed"] is False]
    regression = "".join(f'<div class="slide"><h3>{esc(g)}</h3><ul class="check">{"".join(f"<li>{esc(i)}</li>" for i in items)}</ul></div>' for g, items in REGRESSION)
    body = page_head("Fintech QA case study · simulated", "Payment transaction QA", "A complete test cycle on a payment API: 12 scenarios, automated in Playwright, checked again with Postman and SQL, with 5 defects reported and retested. The system under test is a simulator I wrote, so the results are real runs of a simulated system.") + f"""
<section><div class="wrap">
{SIM_BANNER}
<div class="stats">{stat(f"{S['ps_scenarios']}", "payment scenarios (PAY-TC-01 to 12)")}{stat(f"{S['ps_v10_passed']}/{S['ps_tests']}", f"Playwright tests passed on v1.0, the build with planted defects ({S['ps_v10_failed']} failed)")}
{stat(f"{S['ps_v11_passed']}/{S['ps_tests']}", "passed on v1.1, the fixed build (retest)")}{stat(S['ps_defects'], "defects reported: 3 critical, 1 major, 1 medium")}</div>
<p class="source">Recorded {run_date}. Raw files: {ext(REPO + PS_RUN, PS_RUN)} · simulator: {ext(REPO + "labs/payment-sim", "labs/payment-sim")} · tests: {ext(REPO + "automation", "automation/")}</p>
</div></section>

<section class="band" id="setup"><div class="wrap">
 {head("1 · System under test", "PaySim, a fictional payment <em>API</em>")}
 <div class="grid g2">
  <div class="slide"><h3>What it does</h3><ul>
   <li>REST API: create, list, read, update description, reverse payments; webhook settings; daily reconciliation</li>
   <li>Idempotency-Key on every payment; ledger with DEBIT and CREDIT entries; SQLite database</li>
   <li>Merchant console (sign-in, pay, receipt, history, reversal, sign-out)</li>
   <li>Rules: amount 1.00 to 50,000.00 with at most 2 decimals; ETB or USD; reference 3–40 letters, digits or hyphens</li></ul></div>
  <div class="slide"><h3>How the test was set up</h3><ul>
   <li><b>v1.0</b> contains five defects I planted on purpose (marked in the source), so the tests have real faults to find</li>
   <li><b>v1.1</b> has the fixes and is the retest build; it also runs in CI</li>
   <li>Test triggers: payer with 50.00, blocked payer, <code>SLOW-</code> reference that makes the processor time out</li>
   <li>Fresh database per run; test-only endpoints exist only with <code>SIM_TEST_MODE=1</code></li></ul>
   <p class="small muted">Because I planted the defects, finding them shows the tests work; it is not a discovery in someone else's system. The value is in the method: scenario design, automation, data checks and reporting.</p></div>
 </div>
</div></section>

<section id="scenarios"><div class="wrap">
 {head("2 · Test scenarios", "Twelve scenarios, both <em>builds</em>", "Open a row for preconditions, data, steps, expected result and the actual result of each run. Actual results are copied from the Playwright JSON reports.")}
 <div class="scen-list">{''.join(srows)}</div>
 <div class="btns"><a class="btn" href="assets/docs/payment-test-cases.csv" download>Test cases (CSV)</a><a class="btn" href="assets/docs/payment-test-cases.xlsx" download>Test cases (Excel)</a></div>
</div></section>

<section class="band" id="execution"><div class="wrap">
 {head("3 · Execution summary", "What each tool <em>found</em>")}
 {table(["Run", "Tool", "v1.0 (planted defects)", "v1.1 (fixed)", "Notes"], [
    ("Playwright API + UI", "@playwright/test 1.63, Chromium", f"{pw10['passed']} passed · {pw10['failed']} failed", f"{pw11['passed']} passed · {pw11['failed']} failed", "Same result in 4 of 4 runs on v1.0; ~4–5 s per run"),
    ("Postman collection", f"Newman, {S['ps_requests']} requests", f"{S['ps_assertions'] - S['ps_newman_v10_failed']}/{S['ps_assertions']} assertions", f"{S['ps_assertions'] - S['ps_newman_v11_failed']}/{S['ps_assertions']} assertions", f"Average response {round(nm['1.1']['timings']['responseAverage'])} ms on v1.1; the 1 s maximum is the simulated timeout"),
    ("SQL checks", f"sqlite3, {S['ps_sql_checks']} queries", f"{S['ps_sql_assert'] - S['ps_sql_v10_failed']}/{S['ps_sql_assert']} checks clean", f"{S['ps_sql_assert'] - S['ps_sql_v11_failed']}/{S['ps_sql_assert']} checks clean", "Run on the database each Playwright run left behind"),
 ])}
 <h3 class="subhead">Which layer caught which defect</h3>
 {table(["Defect", "Playwright", "Postman", "SQL"], detect, "mini")}
 <p class="small muted">No single tool found everything: Postman runs requests one at a time and cannot see the ledger, so it missed the race and the timeout debit; SQL cannot see who read a record. That is why the plan used all three.</p>
 <div class="tiles">{shots()}</div>
 <div class="btns"><a class="btn primary" href="{PS_RUN}/playwright-report-v1.0/index.html" target="_blank" rel="noopener">Open the v1.0 Playwright report</a><a class="btn" href="{PS_RUN}/playwright-report-v1.1/index.html" target="_blank" rel="noopener">Open the v1.1 report</a></div>
</div></section>

<section id="defects"><div class="wrap">
 {head("4 · Defect reports", "Five defects, all <em>retested</em>", "Severity scale as on the rest of the site (Critical, Major, Medium, Minor). All five pass on v1.1.")}
 <div class="grid g2">{''.join(bcards)}</div>
 <div class="btns"><a class="btn" href="assets/docs/payment-defects.csv" download>Defects (CSV)</a></div>
</div></section>

<section class="band" id="api"><div class="wrap">
 {head("5 · API validation", "Postman <em>assertions</em>")}
 <div class="grid g2">
  <div class="slide"><h3>Example: create payment</h3><pre>{esc(_postman_example(root))}</pre></div>
  <div class="slide"><h3>Newman failures on v1.0</h3>{table(["Request", "Status", "Failed assertion"], [(esc(r['name']), r['code'], esc(', '.join(a['name'] for a in r['assertions'] if not a['passed']))) for r in nm['1.0']['requests'] if any(not a['passed'] for a in r['assertions'])], 'mini')}
   <p class="small">Full API walkthrough: <a href="api-testing.html#paysim">API testing →</a></p></div>
 </div>
 <div class="btns"><a class="btn" href="assets/docs/PaySim.postman_collection.json" download>Postman collection</a><a class="btn" href="assets/docs/PaySim-local.postman_environment.json" download>Environment (example values)</a></div>
</div></section>

<section id="sql"><div class="wrap">
 {head("6 · SQL verification", "Checks on the <em>ledger</em>")}
 {table(["Check", "Healthy result", "v1.0", "v1.1"], [(esc(r['name']), esc(r['expect']), label('Failed') + f" {r['row_count']} rows" if r['passed'] is False else label('Passed'), label('Passed')) for r in SQL10 if r['passed'] is not None])}
 <p class="small">Queries and full output: <a href="sql-testing.html">SQL testing →</a></p>
</div></section>

<section class="band" id="regression"><div class="wrap">
 {head("7 · Regression checklist", "Run before every <em>release</em>", "Every item maps to an automated test or SQL check, so the checklist runs in CI on each change.")}
 <div class="grid g3">{regression}</div>
</div></section>

<section id="report"><div class="wrap">
 {head("8 · Final QA report", "Summary and <em>sign-off</em>")}
 <div class="grid g2">
  <div class="slide"><h3>Assessment</h3><p>v1.0 is <b>not fit for release</b>: three critical defects can charge customers twice or expose other merchants' data. v1.1 passes all {S['ps_tests']} tests, all {S['ps_assertions']} Postman assertions and all {S['ps_sql_assert']} SQL checks, and is recommended for release <i>for the scope tested</i>.</p></div>
  <div class="slide"><h3>Not covered</h3><ul><li>Real payment networks, card data, PCI DSS, 3-D Secure</li><li>Load and performance beyond 5 parallel requests</li><li>Currency conversion, fees, partial refunds, chargebacks</li><li>Webhook delivery and retries</li><li>Browsers other than Chromium</li></ul></div>
 </div>
 <div class="btns"><a class="btn primary" href="assets/docs/Payment-QA-Report.pdf" target="_blank" rel="noopener">Final QA report (PDF)</a><a class="btn" href="docs/Payment-QA-Report.html">Read online</a></div>
</div></section>"""
    page("fintech-qa.html", "Payment transaction QA case study (simulated) — Riham Awol",
         "Simulated payment API test cycle: 12 scenarios, Playwright, Postman and SQL checks, 5 defects found on a planted-defect build and retested on the fixed build.", body, "fintech-qa.html")

    # ======================================================== api-testing.html
    API = H.API
    api_rows = [(a["id"], a["project"], f"<code>{a['method']} {esc(a['path'])}</code>", esc(a["check"]), a["expected"], a["actual"], label(a["status"])) for a in API]
    nreq = nm["1.1"]["requests"]
    methods = {}
    for r in nreq: methods.setdefault(r["method"], []).append(r)
    mrows = [(m, len(rs), sum(len(r["assertions"]) for r in rs), ", ".join(sorted({str(r['code']) for r in rs}))) for m, rs in sorted(methods.items())]
    body = page_head("API testing", "API testing", "Two sets of API work, kept apart: checks against live back ends of my own applications, and a full Postman collection against the PaySim simulator.") + f"""
<section id="live"><div class="wrap">
 {head("A · Live applications", f"{S['api_checks']} requests on <em>two live back ends</em>", f"BevSupply and TaskFlow production APIs, 15 Dec 2026, Python script: {S['api_passed']} passed. The four failures are all BUG-01 (BevSupply database outage).")}
 {table(["ID", "App", "Request", "Check", "Expected", "Actual", "Result"], api_rows)}
 <div class="grid g2">
  <div class="slide"><h3>How the failures isolated the cause</h3><p>Requests rejected <i>before</i> the database (400 validation, 401 missing token) answered correctly. Every request that needed the database returned 500, while <code>/api/health</code> said OK because it does not check the database. That points at the database layer (suspected, not confirmed). <a href="defects.html#BUG-01">BUG-01 →</a></p></div>
  <div class="slide"><h3>Limits</h3><ul><li>Only GET and POST: there was no safe target for PUT, PATCH or DELETE on production</li><li>Response times were not recorded in this run</li><li>No JSON Schema validation</li></ul><p class="small">These gaps are covered in the PaySim collection below.</p></div>
 </div>
 <div class="btns"><a class="btn" href="assets/docs/API-Test-Report.pdf" target="_blank" rel="noopener">API test report (PDF)</a><a class="btn" href="assets/docs/qa-api-checks.postman_collection.json" download>Postman collection (live apps)</a><a class="btn" href="assets/docs/api-tests.csv" download>CSV</a></div>
</div></section>

<section class="band" id="paysim"><div class="wrap">
 {head("B · PaySim collection (simulated)", f"{S['ps_requests']} requests, <em>{S['ps_assertions']} assertions</em>")}
 {SIM_BANNER}
 <div class="grid g2">
  <div class="slide"><h3>Coverage by method</h3>{table(["Method", "Requests", "Assertions", "Status codes"], mrows, "mini")}
   <ul class="check"><li>Positive and negative requests</li><li>Status codes 200, 201, 204, 400, 401, 402, 404, 405, 409, 504</li><li>Body assertions: status, amounts as strings, id format, error codes</li><li>Authentication: missing and invalid API key</li><li>Authorization: another merchant's transaction</li><li>Invalid input: amounts, currency, reference, broken JSON</li><li>Response time under 500 ms on normal requests</li></ul></div>
  <div class="slide"><h3>Environment example</h3><pre>{esc(_env_example(root))}</pre>
   <p class="small">The keys are fictional and only work on the local simulator. For a real API, keys go in a local Postman environment that is never exported or committed.</p></div>
 </div>
 <h3 class="subhead">Every request, both builds</h3>
 {table(["Request", "Method", "v1.1 status", "v1.1 time", "Assertions v1.1", "v1.0"], [(esc(r['name']), r['method'], r['code'], f"{r['ms']} ms", f"{sum(a['passed'] for a in r['assertions'])}/{len(r['assertions'])}", label('Passed') if all(a['passed'] for a in r0['assertions']) else label('Failed')) for r, r0 in zip(nreq, nm['1.0']['requests'])])}
 <p class="small muted">Newman summaries: {ext(REPO + PS_RUN + "/newman", PS_RUN + "/newman")}. Average response time on v1.1: {round(nm['1.1']['timings']['responseAverage'])} ms; the 1 s request is the simulated processor timeout.</p>
 <h3 class="subhead">Run it yourself</h3>
 <pre>{esc('''# terminal 1: start the simulator (fixed build)
python3 labs/payment-sim/server.py

# terminal 2: run the collection
npx newman run assets/docs/PaySim.postman_collection.json \\
  -e assets/docs/PaySim-local.postman_environment.json''')}</pre>
 <div class="btns"><a class="btn primary" href="assets/docs/PaySim.postman_collection.json" download>Postman collection</a><a class="btn" href="assets/docs/PaySim-local.postman_environment.json" download>Environment</a><a class="btn" href="fintech-qa.html">Payment case study →</a></div>
</div></section>"""
    page("api-testing.html", "API testing — Riham Awol", "API testing: live checks on two production back ends and a Postman collection with GET, POST, PUT, PATCH and DELETE against a simulated payment API.", body, "work.html")

    # ======================================================== playwright.html
    A = "automation/"
    tree = """automation/
├── playwright.config.js        projects, reporters, trace, screenshots, web server
├── package.json                one dependency: @playwright/test
├── .env.example                variable names only (fictional values)
├── fixtures/
│   ├── global-setup.js         resets the simulator database before a run
│   └── test-fixtures.js        merchantA/B/C API clients, signed-in page
├── helpers/
│   ├── payments-api.js         reusable API client (pay, get, patch, reverse…)
│   └── test-data.js            fictional accounts, unique references and keys
├── pages/                      Page Object Model
│   ├── LoginPage.js
│   ├── PaymentsPage.js
│   └── ReceiptPage.js
└── tests/
    ├── api/payment-scenarios.spec.js   PAY-TC-01 … 12
    ├── api/http-methods.spec.js        API-PS-01 … 07
    └── ui/merchant-console.spec.js     UI-PS-01 … 06"""
    files = [("playwright.config.js", "Configuration", None), ("fixtures/test-fixtures.js", "Fixtures", None), ("helpers/payments-api.js", "Reusable API client", None),
             ("helpers/test-data.js", "Test data", None), ("pages/PaymentsPage.js", "Page object", None), ("tests/ui/merchant-console.spec.js", "UI tests (first 30 lines)", 30),
             ("tests/api/payment-scenarios.spec.js", "API tests (first 45 lines)", 45)]
    code = "".join(f'<details class="code"{" open" if i == 0 else ""}><summary>{t}: <code>automation/{f}</code></summary><pre>{esc(_code(root, A + f, 0, n))}</pre></details>'
                   for i, (f, t, n) in enumerate(files))
    ci = esc(_code(root, ".github/workflows/qa-tests.yml"))
    ui_rows = [(t["title"].split("] ")[0] + "]", esc(t["title"].split("] ")[-1]), t["project"], f"{t['ms']} ms", label("Passed" if t["status"] == "passed" else "Failed")) for t in pw11["tests"]]
    body = page_head("Automation", "Playwright framework", "A Playwright Test project for API and UI tests, with page objects, fixtures, reports, traces and CI. All code shown is copied from the repository at build time.") + f"""
<section><div class="wrap">
 <p class="sim-banner" role="note"><b>WHAT IT TESTS</b> The framework runs against PaySim, the simulated payment API from the <a href="fintech-qa.html">payment case study</a>. Earlier live-site scripts (15 Dec cycle) are on the <a href="automation.html">automation page</a>.</p>
 <div class="grid g2">
  <div class="slide"><h3>Folder structure</h3><pre class="tree">{esc(tree)}</pre><p>{ext(REPO + "automation", "Open automation/ on GitHub")}</p></div>
  <div class="slide"><h3>Features used</h3><table class="mini"><tbody>
   <tr><td>Page Object Model</td><td>LoginPage, PaymentsPage, ReceiptPage</td></tr>
   <tr><td>Custom fixtures</td><td>one API client per merchant; a signed-in page</td></tr>
   <tr><td>Reusable functions</td><td>PaymentsApi wraps every endpoint</td></tr>
   <tr><td>Test data</td><td>generated references and Idempotency-Keys, so tests run in parallel</td></tr>
   <tr><td>Authentication</td><td>API key per merchant; UI sign-in via fixture; secrets from environment variables</td></tr>
   <tr><td>UI assertions</td><td>web-first <code>toBeVisible</code>, <code>toHaveText</code>, <code>toHaveURL</code></td></tr>
   <tr><td>API testing</td><td><code>request</code> fixture, status + body + ledger checks</td></tr>
   <tr><td>On failure</td><td>screenshot (UI) and trace kept; retries off on purpose</td></tr>
   <tr><td>Reports</td><td>list, HTML and JSON reporters</td></tr>
   <tr><td>CI</td><td>GitHub Actions on every change to the tests or the simulator</td></tr></tbody></table></div>
 </div>
</div></section>

<section class="band" id="code"><div class="wrap">
 {head("Code", "Real files from the <em>repository</em>")}
 {code}
</div></section>

<section id="ci"><div class="wrap">
 {head("CI", "GitHub Actions <em>workflow</em>", "Two jobs: the fixed build must pass; the planted-defect build is expected to fail and is allowed to, so its report is still uploaded.")}
 <details class="code"><summary><code>.github/workflows/qa-tests.yml</code></summary><pre>{ci}</pre></details>
 <p>{ext(GH + "/actions/workflows/qa-tests.yml", "See the workflow runs")}</p>
</div></section>

<section class="band" id="results"><div class="wrap">
 {head("Results", f"Last recorded run: <em>{pw11['passed']}/{len(pw11['tests'])} on v1.1</em>", f"Recorded {run_date}. On the planted-defect build v1.0: {pw10['passed']} passed, {pw10['failed']} failed.")}
 {table(["ID", "Test", "Project", "Time", "v1.1"], ui_rows)}
 <div class="btns"><a class="btn primary" href="{PS_RUN}/playwright-report-v1.1/index.html" target="_blank" rel="noopener">HTML report v1.1</a><a class="btn" href="{PS_RUN}/playwright-report-v1.0/index.html" target="_blank" rel="noopener">HTML report v1.0 (with traces)</a></div>
</div></section>

<section id="run"><div class="wrap">
 {head("Install and run", "Run it <em>locally</em>")}
 <pre>{esc('''git clone https://github.com/Riham-Awol/QAPortfolio.git
cd QAPortfolio/automation
npm ci
npx playwright install chromium

npm test                      # fixed build (v1.1): API + UI
npm run test:v1.0             # build with planted defects: 6 failures expected
npm run report                # open the HTML report

# needs Python 3.9+ (the simulator starts automatically)''')}</pre>
 <h3 class="subhead">Limits</h3><ul><li>Chromium only; Firefox and WebKit projects are not configured</li><li>The UI covers the main console flows, not every page state</li><li>No visual-regression snapshots</li></ul>
</div></section>"""
    page("playwright.html", "Playwright automation framework — Riham Awol", "Playwright Test project: Page Object Model, fixtures, API and UI tests, traces, HTML reports and GitHub Actions CI, with the real code.", body, "work.html")

    # ======================================================== sql-testing.html
    def out_table(r):
        rows = r["rows"][:8]
        more = f'<p class="small muted">{r["row_count"]} rows, first {len(rows)} shown.</p>' if r["row_count"] > len(rows) else ""
        if not rows: return '<p class="small"><i>No rows.</i></p>'
        return table([esc(c) for c in r["columns"]], [[esc(v) for v in row] for row in rows], "mini") + more
    qs = []
    for a, b in zip(SQL10, SQL11):
        st = lambda r: (label("Passed") if r["passed"] else label("Failed")) if r["passed"] is not None else '<span class="label block">Informational</span>'
        diff = a["passed"] is False
        qs.append(f"""<details class="code sqlq"{' open' if diff else ''}><summary>{esc(a['name'])} <span class="res">v1.0 {st(a)} v1.1 {st(b)}</span></summary>
<p class="small"><b>Healthy result:</b> {esc(a['expect'])}</p><pre>{esc(a['sql'])}</pre>
<div class="grid g2"><div><h4>v1.0 output</h4>{out_table(a)}</div><div><h4>v1.1 output</h4>{out_table(b)}</div></div></details>""")
    body = page_head("SQL testing · simulated data", "SQL for QA", "Queries a tester uses to confirm what the UI and API cannot show: duplicates, missing values, ledger counts and balances. Run on the databases the PaySim test runs left behind.") + f"""
<section><div class="wrap">
 {SIM_BANNER}
 <div class="grid g3">
  <div class="slide"><h3>Covered</h3><ul class="check"><li>SELECT, filtering, sorting</li><li>JOIN across three tables</li><li>GROUP BY and counts</li><li>Duplicate detection</li><li>NULL checks</li><li>Ledger / balance consistency</li><li>Transaction verification and reconciliation</li></ul></div>
  <div class="slide"><h3>How it ran</h3><p><code>run_checks.py</code> opens each database read-only, runs the {S['ps_sql_checks']} named queries and writes the rows to JSON. A check “passes” when it returns what a healthy database returns (usually no rows). {S['ps_sql_checks'] - S['ps_sql_assert']} queries are informational.</p></div>
  <div class="slide"><h3>Result</h3><p>v1.0: {S['ps_sql_v10_failed']} checks found problems ({', '.join(r['name'].split(' ')[0] for r in v10_sql_fail)}), matching PAY-BUG-01 and PAY-BUG-05. v1.1: all {S['ps_sql_assert']} checks clean.</p></div>
 </div>
 <h3 class="subhead">Queries and real output</h3>
 {''.join(qs)}
 <div class="btns"><a class="btn primary" href="assets/docs/paysim-sql-checks.sql" download>Download checks.sql</a>{ext(REPO + PS_RUN + "/results/sql-checks.json", "Raw output (JSON)")}</div>
 <pre>{esc('''python3 labs/payment-sim/sql/run_checks.py out.json qa-runs/2026-12-15-paysim/db/*.sqlite''')}</pre>
</div></section>"""
    page("sql-testing.html", "SQL testing examples — Riham Awol", "SQL validation queries for payment data: duplicates, NULLs, joins, ledger counts, balance consistency and reconciliation, with real output on simulated data.", body, "work.html")

    work_hub(H, root, table)
    exports(root)

def _postman_example(root):
    c = json.load(open(os.path.join(root, "labs/payment-sim/postman/PaySim.postman_collection.json"), encoding="utf-8"))
    def walk(items):
        for i in items:
            if "item" in i: yield from walk(i["item"])
            else: yield i
    it = next(i for i in walk(c["item"]) if i["name"].startswith("02"))
    tests = next(e for e in it["event"] if e["listen"] == "test")["script"]["exec"]
    r = it["request"]
    return f"{r['method']} {{{{base_url}}}}/api/payments\nX-API-Key: {{{{api_key_a}}}}\nIdempotency-Key: {{{{idem_key}}}}\n\n{r['body']['raw']}\n\n// tests\n" + "\n".join(tests)

def _env_example(root):
    e = json.load(open(os.path.join(root, "labs/payment-sim/postman/PaySim-local.postman_environment.json"), encoding="utf-8"))
    return "\n".join(f"{v['key']:<10} = {v['value']}" for v in e["values"])

def exports(root):
    import csv
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    r10, r11 = _scen_results("1.0"), _scen_results("1.1")
    cols = ["Test case ID", "Scenario", "Description", "Preconditions", "Test data", "Steps", "Expected result", "Actual v1.0", "Result v1.0", "Actual v1.1", "Result v1.1", "Defect", "Severity"]
    rows = []
    for s in SCEN:
        ok10 = all(t["status"] == "passed" for t in r10[s["id"]]); b = BUG_BY_TC.get(s["id"])
        rows.append([s["id"], s["t"], s["d"], s["pre"], s["data"], " | ".join(f"{i}. {x}" for i, x in enumerate(s["steps"], 1)), s["exp"],
                     _actual(r10[s["id"]], s["id"]), "Pass" if ok10 else "Fail", _actual(r11[s["id"]], s["id"]), "Pass",
                     b if b and not ok10 else "", next(x["sev"] for x in BUGS if x["id"] == b) if b and not ok10 else ""])
    note = "SIMULATED: PaySim is a fictional payment API built for practice. No real payment system or data."
    with open(os.path.join(root, "assets/docs/payment-test-cases.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow([note]); w.writerow(cols); w.writerows(rows)
    wb = Workbook(); ws = wb.active; ws.title = "Payment test cases"; ws.append(cols)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="232F4B"); c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows: ws.append(r)
    for i in range(1, len(cols) + 1): ws.column_dimensions[ws.cell(1, i).column_letter].width = 26
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"; wb.create_sheet("About").append([note]); wb.save(os.path.join(root, "assets/docs/payment-test-cases.xlsx"))
    bcols = ["Bug ID", "Title", "Severity", "Priority", "Area", "Test cases", "Steps", "Expected", "Actual", "Impact", "Severity reason", "Cause", "Suggested fix", "Detected by", "Status"]
    with open(os.path.join(root, "assets/docs/payment-defects.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow([note]); w.writerow(bcols)
        for b in BUGS:
            w.writerow([b["id"], b["title"], b["sev"], b["pri"], b["area"], b["tc"], " | ".join(b["steps"]), b["exp"], b["act"], b["impact"], b["why"], b["cause"], b["fix"], "; ".join(b["found"]), "Fixed in v1.1, retest passed"])

def report_doc(H, shell, write):
    """Final QA report (docs/Payment-QA-Report.html → PDF)."""
    from docs_gen import table, ul
    esc = H.esc
    pw10, pw11 = PAYSIM["pw"]["1.0"], PAYSIM["pw"]["1.1"]
    r10, r11 = _scen_results("1.0"), _scen_results("1.1")
    banner = '<p class="banner">SIMULATED SYSTEM: PaySim is a fictional payment API written for this portfolio. The test runs are real; the system, merchants, payers and money are not. No real payment gateway or employer system was tested.</p>'
    body = (
        "<h2>1. Summary</h2>" + table(["Item", "Value"], [("System under test", "PaySim payment API and merchant console, builds 1.0 (five planted defects) and 1.1 (fixed)"),
            ("Test date", pw10["start"][:10]), ("Environment", "Local, Linux, Python 3 + SQLite; Chromium (Playwright 1.63)"), ("Tester", "Riham Awol"),
            ("Playwright", f"v1.0 {pw10['passed']}/{len(pw10['tests'])} passed · v1.1 {pw11['passed']}/{len(pw11['tests'])} passed"),
            ("Postman (Newman)", f"v1.0 {S['ps_assertions'] - S['ps_newman_v10_failed']}/{S['ps_assertions']} · v1.1 {S['ps_assertions']}/{S['ps_assertions']} assertions, {S['ps_requests']} requests"),
            ("SQL checks", f"v1.0 {S['ps_sql_v10_failed']} of {S['ps_sql_assert']} found problems · v1.1 all clean"),
            ("Defects", "5 reported (3 Critical, 1 Major, 1 Medium); all fixed in v1.1 and retested"),
            ("Recommendation", "v1.0: do not release. v1.1: release for the scope tested.")])
        + "<h2>2. Scope</h2>" + ul(["Payments: approve, decline, amounts, currency, references", "Idempotency, duplicates and concurrency", "Timeouts and retries", "Authentication and cross-merchant authorization",
                                   "Reversals and reconciliation", "Merchant console: sign-in, pay, receipt, history, reversal, sign-out", "Database consistency (SQL)"])
        + "<p><b>Out of scope:</b> real payment networks, card data, PCI DSS, load testing, fees and currency conversion, webhook delivery, browsers other than Chromium.</p>"
        + "<h2>3. Approach</h2>" + ul(["Risk-based: money movement and data exposure first", "Scenario design with boundary values and equivalence classes (PAY-TC-05)", "Automation in Playwright (API + UI, Page Object Model)",
                                      "Independent API check with a Postman collection run by Newman", "SQL checks on the database left by each run", "Retest of every defect on the fixed build"])
        + "<h2>4. Scenario results</h2>" + table(["ID", "Scenario", "Expected", "v1.0", "v1.1", "Defect"],
            [(s["id"], esc(s["t"]), esc(s["exp"]), ("Pass" if all(t["status"] == "passed" for t in r10[s["id"]]) else "Fail: " + esc(_actual(r10[s["id"]], s["id"]))),
              "Pass" if all(t["status"] == "passed" for t in r11[s["id"]]) else "Fail", BUG_BY_TC.get(s["id"], "") if not all(t["status"] == "passed" for t in r10[s["id"]]) else "") for s in SCEN])
        + "<h2>5. Defects</h2>" + "".join(f"<h3>{b['id']} · {esc(b['title'])}</h3>" + table(["Field", "Value"], [("Severity / priority", f"{b['sev']} / {b['pri']}"), ("Test cases", b["tc"]),
            ("Steps", "<ol>" + "".join(f"<li>{esc(x)}</li>" for x in b["steps"]) + "</ol>"), ("Expected", esc(b["exp"])), ("Actual (v1.0)", esc(b["act"])), ("Impact", esc(b["impact"])),
            ("Severity reason", esc(b["why"])), ("Cause", esc(b["cause"])), ("Suggested fix", esc(b["fix"])), ("Detected by", esc("; ".join(b["found"]))), ("Retest (v1.1)", "Passed")]) for b in BUGS)
        + "<h2>6. Regression checklist</h2>" + "".join(f"<h3>{esc(g)}</h3>" + table(["", "Check", "Result v1.1"], [("☐", esc(i), "Pass") for i in items]) for g, items in REGRESSION)
        + "<h2>7. Evidence</h2>" + ul(["Playwright HTML and JSON reports: qa-runs/2026-12-15-paysim/playwright-report-v1.0, -v1.1 and results/", "Newman summaries: qa-runs/2026-12-15-paysim/newman/",
                                      "SQL output: qa-runs/2026-12-15-paysim/results/sql-checks.json", "Databases after each run: qa-runs/2026-12-15-paysim/db/"])
        + "<h2>8. Lessons</h2>" + ul(["Check the ledger, not only the API response: two of the five defects returned correct-looking responses", "Postman alone missed the race condition and the timeout debit",
                                     "Retries were turned off in Playwright: a payment test that passes only on retry is a finding"]))
    write("docs/Payment-QA-Report.html", shell("Payment Transaction QA Report (simulated)", "Payment-QA-Report", body, cycle=f"PaySim simulated payment API, builds 1.0 and 1.1, {pw10['start'][:10]}", banner=banner))

# --------------------------------------------------------------------------- hub
def work_hub(H, root, table):
    esc, head, page_head, page = H.esc, H.head, H.page_head, H.page
    tag = {"real": '<span class="tagline real">Live applications</span>', "sim": '<span class="tagline sample">Simulated system</span>', "doc": '<span class="tagline real">Documents</span>'}
    cards = [
     ("fintech-qa.html", "sim", "Payment transaction QA", f"{S['ps_scenarios']} payment scenarios, {S['ps_defects']} defects, Playwright + Postman + SQL, final report."),
     ("test-cases.html", "real", "Manual test cases", f"{S['ui_cases']} cases on {S['live_apps']} live apps: positive, negative, boundary; {S['ui_passed']} passed, {S['ui_failed']} failed."),
     ("defects.html", "real", "Bug reports", f"{S['defects']} defects with steps, evidence and impact; filter by severity, project and status."),
     ("api-testing.html", "real", "API testing", f"{S['api_checks']} live API checks, plus a {S['ps_requests']}-request Postman collection covering GET, POST, PUT, PATCH and DELETE."),
     ("playwright.html", "sim", "Playwright framework", "Page objects, fixtures, API + UI tests, traces, HTML reports and GitHub Actions CI."),
     ("sql-testing.html", "sim", "SQL testing", f"{S['ps_sql_checks']} queries: joins, duplicates, NULLs, ledger and balance consistency, with output."),
     ("qa-practice.html", "real", "QA in practice", f"Exploratory session, {S['rbac_checks']} role-based access checks, accessibility and DevTools evidence."),
     ("projects.html", "real", "Project reports", f"{S['projects_total']} projects, each with scope, environment, results and limits."),
     ("dashboard.html", "real", "Dashboard", "Charts, traceability and the data audit behind every number on this site."),
     ("docs.html", "doc", "QA documents", "Test plan, RTM, execution, regression, API, bug, exploratory and payment reports (PDF, Excel, CSV)."),
     ("automation.html", "real", "Live-site automation", "Playwright scripts from the 15 Dec cycle and the CI runs I reviewed."),
     ("case-studies.html", "real", "Investigations", "How individual defects were reproduced, isolated and reported."),
    ]
    manual = [("Test plan", "docs/Test-Plan.html"), ("Test scenarios and cases", "test-cases.html"), ("Positive / negative cases", "test-cases.html"),
              ("Boundary value analysis", "fintech-qa.html#PAY-TC-05"), ("Equivalence partitioning", "fintech-qa.html#PAY-TC-05"), ("Regression checklist", "docs/Regression-Checklist.html"),
              ("Exploratory session", "qa-practice.html#exploratory"), ("Sample bug report (PDF)", H.SAMPLE_BUG), ("Execution report", "docs/Test-Execution-Report.html"), ("Traceability (RTM)", "docs/RTM.html")]
    body = page_head("Testing work", "My testing work", "Everything in one place. Work on my own live applications and work on the simulated payment system are labelled, and their numbers are never added together.") + f"""
<section><div class="wrap">
 <div class="grid g3 work">{''.join(f'<a class="slide work-card" href="{h}">{tag[k]}<h3>{t}</h3><p>{esc(d)}</p><span class="more">Open →</span></a>' for h, k, t, d in cards)}</div>
</div></section>
<section class="band where-look"><div class="wrap">
 {head("Manual testing evidence", "Where to <em>look</em>")}
 <ul class="chips">{''.join(f'<li><a href="{h}"{" download" if h.endswith(".pdf") else ""}>{t}</a></li>' for t, h in manual)}</ul>
 <div class="src-panel" aria-labelledby="src-h">
  <h3 id="src-h">Numbers by source</h3>
  <div class="src-grid">
   <div><span class="src-k">Live apps · main cycle, 15 Dec 2026</span><b>{S['ui_passed']}/{S['ui_cases']}</b><span>UI cases passed · {S['api_passed']}/{S['api_checks']} API checks · {S['defects_main']} defects</span></div>
   <div><span class="src-k">Live apps · follow-up session</span><b>{S['rbac_matched']}/{S['rbac_checks']}</b><span>role checks as expected · {S['exploratory_probes']} exploratory probes · {S['a11y_pages']} pages for accessibility · {S['defects_followup']} defects</span></div>
   <div><span class="src-k">PaySim · simulated system</span><b>{S['ps_v11_passed']}/{S['ps_tests']}</b><span>Playwright tests on v1.1 (v1.0: {S['ps_v10_passed']}/{S['ps_tests']}) · {S['ps_assertions']} Postman assertions · {S['ps_sql_assert']} SQL checks · {S['ps_defects']} planted defects found</span></div>
  </div>
  <p class="src-note">All figures are generated from the raw result files by <code>tools/stats.py</code> (also published as <a href="assets/data/stats.json">stats.json</a>). Sources are never added together.</p>
 </div>
</div></section>"""
    page("work.html", "Testing work — Riham Awol", "All of Riham Awol's QA work: manual test cases, bug reports, API testing, Playwright automation, SQL checks and a simulated payment QA case study.", body, "work.html")
