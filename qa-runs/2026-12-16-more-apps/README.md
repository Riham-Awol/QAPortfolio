# QA test runs: Ancharo, AFUR Management System and the agro-processing ERP

Run on 16 Dec 2026. Each application was run locally from its repository code and tested
end to end. The live deployments were not tested: their hosts are not reachable from the test
network. Xer Store's own repository test suite (6/6 passed) is in `xer-store-npm-test.txt`.

Test data is the data each repository seeds, plus records the tests create. Test accounts used
passwords generated for the run; none are stored here.

| Application | Environment | Tests | Passed | Failed | Blocked | Defects |
|---|---|---|---|---|---|---|
| AFUR Management System | Node.js 22, Express API + MongoDB 7.0, React (Vite) front end; Chromium via Playwright | API 23 · UI 10 | 26 | 7 | 0 | 4 |
| Ancharo | Static site served locally; Supabase not reachable; Chromium via Playwright | UI 16 | 14 | 1 | 1 | 1 |
| Agro-processing ERP | Odoo 17 Community (Python 3.12) + PostgreSQL 16, 7 custom modules | build checks 4 · functional 10 · API 13 | 24 | 3 | 0 | 3 |

The numbers here are separate from the 15 Dec 2026 test cycle and are not added to it.

## Defects

| ID | Application | Severity | Summary | Found by |
|---|---|---|---|---|
| AF-BUG-01 | AFUR | High | When the server starts without ADMIN_USERNAME, ADMIN_PASSWORD and JWT_SECRET it falls back to a username, password and signing secret written in `src/auth.js`, which is public; the fallback login is accepted and issues a token. The server should refuse to start without them. | AF-API-06 |
| AF-BUG-02 | AFUR | Medium | A negative order discount raises the price: 1 × 450 with discount -1000 gives a total of 1,667.50 instead of at most 517.50, in the API and in the POS (the field has min="0" but accepts a typed minus). | AF-API-16, AF-UI-06 |
| AF-BUG-03 | AFUR | Low | Invalid input returns HTTP 500 with the database's internal message instead of 400/404 (negative selling price, negative unit price, malformed record id). | AF-API-10, AF-API-17, AF-API-21 |
| AF-BUG-04 | AFUR | Medium | On a 390 px phone the dashboard is 135 px wider than the screen and scrolls sideways: a hidden chart tooltip box and the low-stock card run past the edge. | AF-UI-10 |
| AN-BUG-01 | Ancharo | Low | When the database cannot be reached, sign-in shows the raw browser error "Failed to fetch", also in Amharic mode, with no advice to try again. | AN-12 |
| ERP-BUG-01 | ERP | High | Collection centres are invisible to every normal user (admin included: 0 of 5). The multi-company rule `[('warehouse_id.company_id', 'in', company_ids + [False])]` drops centres without a depot warehouse, and the warehouse is optional; the field agents' sync API then answers "Unknown collection centre" for every centre. | ERP-API-07 |
| ERP-BUG-02 | ERP | High | A numeric HACCP check recorded with no measurement is stored as 0.0 and scored "pass" (tested on CCP-2 Residual Moisture). Option checks correctly refuse this. A critical control point can be passed without measuring. | ERP-F06 |
| ERP-BUG-03 | ERP | Medium | A limit of 0 is treated as "no limit" (`if limit_max and value > limit_max`), so a zero-tolerance control point (maximum 0) never fails: a reading of 3 passed and nothing was quarantined. No shipped control point uses 0 today. | ERP-F09 |

No defect has been fixed or retested.

## AFUR Management System

Backend started twice: once with test credentials set in the environment (port 4000) and once with
none set (port 4001, for AF-API-06). Database seeded with `node seed.js` (10 products).

### API (18/23 passed)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| AF-API-01 | Health check | 200 and ok: true | 200 {"ok":true,"name":"AFUR Import PLC API"} | Passed |
| AF-API-02 | Protected endpoint without a token | 401 Not authenticated | 401 Not authenticated | Passed |
| AF-API-03 | Login with a wrong password | 401, no token | 401 Invalid username or password | Passed |
| AF-API-04 | Login with the configured test account | 200 with a token | 200, token issued: true | Passed |
| AF-API-05 | Tampered token is refused | 401 | 401 Session expired, please log in again | Passed |
| AF-API-06 | Server started without credentials in the environment | The server refuses to start, or the fallback login is refused | 200: the fallback login from the source code was accepted and a token issued (true); the same values are public in the repository | Failed (High) |
| AF-API-07 | Product list returns the seeded catalogue | 10 seeded products | 200, 10 products | Passed |
| AF-API-08 | Low-stock filter | Only products at or below their reorder level (seed: SRR-COR-01, stock 2, level 5) | SRR-COR-01 | Passed |
| AF-API-09 | Create a product with opening stock | 201; one "initial" movement of +5 | 201; movements: initial 5 | Passed |
| AF-API-10 | Create a product with a negative selling price | 400 with a validation message | 500 Product validation failed: sellPrice: Path `sellPrice` (-50) is less than minimum allowed  | Failed (Low) |
| AF-API-11 | Duplicate product code | 400 or 409 "code already exists" | 400 Product code already exists | Passed |
| AF-API-12 | Cash sale: totals, tax and stock | Subtotal 10,400, VAT 15% 1,560, total 11,960, paid; stock 12 → 10; a "sale" movement of -2 | 201; SAL-00001: subtotal 10400, tax 1560, total 11960, paid true; stock now 10 | Passed |
| AF-API-13 | Sale for more than the stock | 400 "Not enough stock", stock unchanged | 400 Not enough stock for Front Windshield — Toyota Corolla: 10 available, 99 requested; stock 10 | Passed |
| AF-API-14 | Sale with zero or negative quantities only | 400 "Sale needs at least one item" | 400 Sale needs at least one item | Passed |
| AF-API-15 | Split payment, then partial payment | Unpaid after 1,000; paid after the 725 | total 1725; paid after 1,000: false; after 725: true | Passed |
| AF-API-16 | Negative order discount | 400; a discount cannot add to the price | 201; draft saved with subtotal 450, discountTotal -1000, total 1667.5 (450 + VAT would be 517.5) | Failed (Medium) |
| AF-API-17 | Negative unit price in a sale | 400 with a validation message | 500 Sale validation failed: items.0.unitPrice: Path `unitPrice` (-450) is less than minimum allowed valu | Failed (Low) |
| AF-API-18 | Draft does not move stock; completing it does | Stock 8 after the draft, 7 after completing | after draft 8; after completing 7 (completed) | Passed |
| AF-API-19 | Void a sale returns the stock | Status void; FW-COR-01 back to 12; a "void" movement of +2 | 200; stock 12; movements void 2, sale -2, initial 12 | Passed |
| AF-API-20 | Offline sale synced twice | One sale; the second call returns the first | same sale: true; stock 25 → 24 | Passed |
| AF-API-21 | Malformed record id | 400 or 404 with a clear message | 500 Cast to ObjectId failed for value "not-an-id" (type string) at path "_id" for model "Sale" | Failed (Low) |
| AF-API-22 | Profit and loss matches the sales | Revenue = sum of completed sales totals; gross profit = revenue - VAT - cost of goods | report revenue 8050 vs sales 8050; gross profit 2550 vs 2550.00 | Passed |
| AF-API-23 | Cash drawer shift | Expected cash 1,805; difference -5 | 201/200; expected 1805, difference -5 | Passed |

### UI (8/10 passed)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| AF-UI-01 | Sign in with a wrong password | An error message; stays on the sign-in form | Shown: "Invalid username or password" | Passed |
| AF-UI-02 | Sign in with the test account | Dashboard with the sidebar | Dashboard loaded; sidebar has 11 links | Passed |
| AF-UI-03 | Every page opens | Each page shows its heading; no console errors | 11 pages: Dashboard, Point of Sale, Sales, Inventory, Purchases / Stock In, Expenses, Customers, Suppliers, Staff, Cash Drawer / Shifts, Reports & Analytics; console errors: 0 | Passed |
| AF-UI-04 | Sell an item at the point of sale | Sale completed dialog with a number; Hiace stock 4 → 3 | Sale SAL-00008 completed; Hiace stock now 3 | Passed |
| AF-UI-05 | Sale without payment is flagged | A note that the sale will be marked UNPAID | UNPAID note shown | Passed |
| AF-UI-06 | Negative order discount in the POS | The field refuses it, or the total stays at 517.50 or less | Button reads "Complete sale · 1,667.50": the negative discount raised the total | Failed (Medium) |
| AF-UI-07 | Offline sale is queued and synced | Offline banner and "1 sale pending sync"; after reconnecting the pending count clears and the sale is in Sales | offline: banner true, "○ Offline · 1 sale pending syncLog out"; online: "● OnlineLog out"; sales listed: 6 | Passed |
| AF-UI-08 | Low-stock alert on the dashboard | SRR-COR-01 (stock 2, reorder level 5) listed as low stock | Listed under low stock | Passed |
| AF-UI-09 | Log out | Sign-in form, also after reload | Sign-in form shown, also after reload | Passed |
| AF-UI-10 | Phone width (390 px) | No sideways scrolling; content readable | The dashboard is 135px wider than the screen and scrolls sideways (a chart tooltip box and the low-stock card run past the edge); POS fits (0px) | Failed (Medium) |

Scripts: `afur/api.mjs`, `afur/ui.js`. Raw results: `afur/*-results.json`.

## Ancharo

Served with a static file server. Supabase requests are blocked, so the site runs as it does when
its database is unreachable. Extension-less links were resolved the way Vercel does (`cleanUrls`).

### UI (14 passed, 1 failed, 1 blocked of 16)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| AN-01 | Every page loads | HTTP 200, a title and one main heading on each | 10/10 pages: 200 with a title and a heading | Passed |
| AN-02 | Internal links and images | No broken links; every image loads | 72 link checks and 51 images: none broken | Passed |
| AN-03 | Switch to Amharic and back | Amharic text and lang="am"; the choice is kept on other pages; EN restores English | home lang am, heading "ከተማችን፣ ቤታችን፣ ነገአችን።"; about am; after EN en | Passed |
| AN-04 | Untranslated English left in Amharic mode | No English text left (names, numbers and brands aside) | none | Passed |
| AN-05 | Impact calculator | 2000 → 8 sets of textbooks, 4 desks, 1 metre of drainage, 13% of a street light; 100 → 40% of textbooks; -500 → treated as 0 | 2000: 8 sets of textbooks for students 4 new school desks 1 metre of road drainage 13% of a solar street light… / 100: 40% of a set of textbooks for a student … / -500: 0% of a set of textbooks for a… | Passed |
| AN-06 | Campaign countdown and progress | Countdown numbers shown; progress bar width equals the percentage shown | countdown "⏳ 197 days left"; 25% shown, bar 25% | Passed |
| AN-07 | Gallery filter and viewer | Only Projects photos shown; viewer opens, moves, closes with Esc | filters: All/Landscapes/City life/Projects; 2 photos after filter (projects); viewer opened true, next changed photo true, Esc closed true | Passed |
| AN-08 | Copy bank account number | The account number is on the clipboard; button shows "Copied ✓" | clipboard matches the account number: true; button "Copied ✓" | Passed |
| AN-09 | Donate QR code | A QR code image; clicking Download saves a PNG | QR shown: true; download: ancharo-donate-qr.png | Passed |
| AN-10 | Share links | WhatsApp, Telegram, Facebook and X links carry the address of the site being viewed | 4 share links; all contain the site address: true | Passed |
| AN-11 | Phone number validation on sign-in | "Please check your phone number." and no request sent | message shown: true; auth requests sent: 0 | Passed |
| AN-12 | Sign-in when the database cannot be reached | An error message telling the user to try again; the button usable again | The raw browser error "Failed to fetch" is shown, in English also in Amharic mode, with no advice to try again; button: Sign in (disabled false) | Failed (Low) |
| AN-13 | Sign in, upload a receipt, admin panel | Account created; receipt shown as pending; admin can approve it | Not run: these features need the Supabase project, which this test network cannot reach | Blocked |
| AN-14 | Phone layout (390 px) | No sideways scrolling; floating Donate button shown after scrolling | overflow: none on 7 pages; floating Donate button: true | Passed |
| AN-15 | Console errors with the database unreachable | No JavaScript errors other than the blocked network requests | none | Passed |
| AN-16 | Accessibility basics | All present | none found | Passed |

Not tested: accounts, receipt upload, admin panel, votes and volunteers (all need Supabase).
Script: `ancharo/ui.js`.

## Agro-processing ERP (Odoo 17 add-ons)

### Build checks (4/4 passed)

| Check | Result |
|---|---|
| Create the database with Ethiopia / ETB (`tools/create_db.py`) | Passed |
| Install all 7 modules on a fresh database | Passed: 96 s, no errors |
| Run the repository's demo cycle (`tools/seed_demo.py`): sourcing, intake, 3-stage drying, release checks, packing, genealogy, mock recall, consignment, KPI and impact | Passed (`erp/demo-cycle-output.txt`) |
| Run the repository's smoke test (`tools/smoke_test.py`), then upgrade all 7 modules and run it again | 14/14 passed before and after the upgrade (`erp/smoke-test-output.txt`) |

### Functional tests of the quality rules (8/10 passed)

Run in `odoo-bin shell`; every change is rolled back afterwards.

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| ERP-F01 | Moisture exactly at the tomato limit | Pass (the limit is inclusive); run not blocked | tomato limit 12.0%: 12.0% recorded as pass; run still running | Passed |
| ERP-F02 | Moisture above the limit blocks the run | Fail; the run is quarantined and blocked from packing; an NCR is opened | result fail; run quarantine, blocked True; NCR NCR/2026/0004 opened | Passed |
| ERP-F03 | NCR cannot be closed before a disposition | Refused with a message | Refused: "Agree the disposition on NCR/2026/0004 before closing it." | Passed |
| ERP-F04 | Disposition needs a root cause | Refused with a message | Refused: "Record the root cause of NCR/2026/0004 before agreeing a disposition. A disposition withou" | Passed |
| ERP-F05 | Option check without an answer | Refused: a measurement must be entered | Refused: "Enter a measurement on QC/202612/00017 before recording it." | Passed |
| ERP-F06 | Numeric CCP recorded with no measurement | Refused: "Enter a measurement" (as for option checks) | Recorded without any value entered: stored as 0.0 % moisture and scored "pass" | Failed (High) |
| ERP-F07 | Waiver needs a written justification | Refused with a message | Refused: "A waiver on QC/202612/00019 must carry a written justification in the notes." | Passed |
| ERP-F08 | Control point with minimum above maximum | Refused (validation error) | Refused: "On QA-T1 the minimum limit is above the maximum limit." | Passed |
| ERP-F09 | Zero-tolerance limit (maximum 0) | Fail; the run is quarantined and an NCR opened | Zero-tolerance limit (max 0): a reading of 3 was scored "pass"; the run stayed "released" and no NCR was opened (False) | Failed (Medium) |
| ERP-F10 | A lot with a failed check cannot be released | Lot quarantined; release refused | Refused: "Lot LOT-DRY-PINE-20261216-00005 still carries 1 failed check(s). Waive them expl"; lot state quarantine | Passed |

### HTTP / API and access tests (12/13 passed)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| ERP-API-01 | Public trace page for a retail lot | 200; shows the origin (region, union, outgrower count); no farmer names, phone numbers or prices | 200; origin shown: true; farmer names in page: 0; price shown: false | Passed |
| ERP-API-02 | Unknown code on the trace page | A friendly "not found" page, not an error | 200; "Trace We could not find lot NOT-A-LOT-123" | Passed |
| ERP-API-03 | Trace API for a retail lot | status ok with provenance; no personal data | status ok; keys: lot, product, released, quality_state, expiry, regions, cooperatives, outgrower_count; farmer names: 0 | Passed |
| ERP-API-04 | Trace API for an unknown lot | status error, code not_found | {"status":"error","error":{"code":"not_found","message":"Unknown lot code."}} | Passed |
| ERP-API-05 | Sourcing API without signing in | Refused (session required) | error: odoo.http.SessionExpiredException | Passed |
| ERP-API-06 | Field agent signs in and loads the offline cache | ok with farmers, crops and grade prices | status ok; 6 farmers, 3 crops, 10 prices | Passed |
| ERP-API-07 | Collection centres are visible to users | All 5 centres listed for both | admin sees 0, field agent sees 0: the multi-company rule [('warehouse_id.company_id','in',company_ids + [False])] hides every centre without a depot warehouse, and the warehouse is optional; sync calls then fail with "Unknown collection centre" | Failed (High) |
| ERP-API-08 | Offline field purchase: server sets the price | Order created; the price comes from the grade matrix, not the client | ok FPO/202612/00008; price used 24 ETB/kg (client sent 1) | Passed |
| ERP-API-09 | Replaying the same offline document | duplicate: true, same id; no second order | duplicate true; same id true; orders with this ref: 1 | Passed |
| ERP-API-10 | Missing client_ref | error asking for client_ref | client_ref is required so the replay stays idempotent. | Passed |
| ERP-API-11 | Unknown outgrower | not_found error; nothing created | not_found: Unknown outgrower FRM/99999. | Passed |
| ERP-API-12 | Negative weight in a field purchase | Refused; a weighing cannot be negative | The operation cannot be completed: Gross weight cannot be negative. | Passed |
| ERP-API-13 | Field agent cannot read accounting | Access error | odoo.exceptions.AccessError | Passed |

After ERP-API-07, centre AMC01 was linked to the main warehouse (`erp/workaround.py`) so the sync API
could be tested further. The field-agent test user was given an e-mail address, because Odoo cannot
post the order's chatter message without one.

Scripts: `erp/func.py`, `erp/http.mjs`.
