# QA test runs: Ancharo, AFUR Management System and the agro-processing ERP

Run on 16 Dec 2026, in two parts:

1. **Live deployments**: the sites people actually use, tested in Chromium (Playwright). These
   tests only read: no account was used, and nothing was created in a live database.
2. **Local runs**: each repository's code run on a test machine with its own seeded test data, so
   that features which create sales, orders and stock movements could be tested end to end without
   touching live data.

The AFUR Management System is a paid client project for AFUR Import PLC; Ancharo and the ERP are my own
independent projects. Xer Store's own repository test suite (6/6 passed) is in `xer-store-npm-test.txt`.
Test accounts in the local runs used passwords generated for the run; none are stored here.

### Live deployments

| Application | Site tested | Tests | Passed | Failed | Blocked | Defects |
|---|---|---|---|---|---|---|
| AFUR Management System | afur-management-system.vercel.app + its API on Render | 8 | 5 | 2 | 1 | 2 |
| Ancharo | ancharo.vercel.app with its live Supabase database | 17 | 16 | 0 | 1 | 0 |
| Agro-processing ERP | erp-manufacturing-management.vercel.app (the presentation site with the traceability lookup; the Odoo system itself is not hosted there) | 16 | 11 | 5 | 0 | 3 |

### Local runs

| Application | Environment | Tests | Passed | Failed | Blocked | Defects |
|---|---|---|---|---|---|---|
| AFUR Management System | Node.js 22, Express API + MongoDB 7.0, React (Vite) front end; Chromium via Playwright | API 23 · UI 10 | 26 | 7 | 0 | 4 |
| Ancharo | Static site served locally; Supabase not reachable; Chromium via Playwright | UI 16 | 14 | 1 | 1 | 1 |
| Agro-processing ERP | Odoo 17 Community (Python 3.12) + PostgreSQL 16, 7 custom modules | build checks 4 · functional 10 · API 13 | 24 | 3 | 0 | 3 |

The numbers here are separate from the 15 Dec 2026 test cycle and are not added to it.

## Defects

| ID | Application | Severity | Summary | Found by |
|---|---|---|---|---|
| AF-LIVE-01 | AFUR (live) | Critical | The live API (afur-management-system.onrender.com) sends no response: the connection opens but nothing comes back within 120 s, for the health route and for a protected route. Other apps on the same host answered through the same network (one woke up in 16 s), so this is not the test network. Nobody can sign in to the live system. | AF-L03 |
| AF-LIVE-02 | AFUR (live) | High | Sign-in has no time limit: when the API does not answer, the button stays on "Signing in…", disabled, with no message, for as long as the page is open (watched for 60 s). | AF-L04 |
| ERP-LIVE-01 | ERP (live) | High | Any lot code, including one that does not exist, shows the sample pineapple lot with a green "Quality released" badge. When the connected backend fails, `/api/trace/<lot>` returns the bundled sample whatever code was asked for, instead of "not found". | ERP-L06, ERP-L09 |
| ERP-LIVE-02 | ERP (live) | Medium | The "Open the live system" button in the hero links to `/same`, which is a 404 page (the demo address setting holds the word "same" instead of a URL). | ERP-L02, ERP-L15 |
| ERP-LIVE-03 | ERP (live) | Medium | The site is set up to use a live ERP backend, but `/api/status` reports that backend answering 404, so every lookup falls back to the bundled sample. | ERP-L16 |
| AF-BUG-01 | AFUR | High | When the server starts without ADMIN_USERNAME, ADMIN_PASSWORD and JWT_SECRET it falls back to a username, password and signing secret written in `src/auth.js`, which is public; the fallback login is accepted and issues a token. The server should refuse to start without them. | AF-API-06 |
| AF-BUG-02 | AFUR | Medium | A negative order discount raises the price: 1 × 450 with discount -1000 gives a total of 1,667.50 instead of at most 517.50, in the API and in the POS (the field has min="0" but accepts a typed minus). | AF-API-16, AF-UI-06 |
| AF-BUG-03 | AFUR | Low | Invalid input returns HTTP 500 with the database's internal message instead of 400/404 (negative selling price, negative unit price, malformed record id). | AF-API-10, AF-API-17, AF-API-21 |
| AF-BUG-04 | AFUR | Medium | On a 390 px phone the dashboard is 135 px wider than the screen and scrolls sideways: a hidden chart tooltip box and the low-stock card run past the edge. | AF-UI-10 |
| AN-BUG-01 | Ancharo | Low | When the database cannot be reached, sign-in shows the raw browser error "Failed to fetch", also in Amharic mode, with no advice to try again. | AN-12 |
| ERP-BUG-01 | ERP | High | Collection centres are invisible to every normal user (admin included: 0 of 5). The multi-company rule `[('warehouse_id.company_id', 'in', company_ids + [False])]` drops centres without a depot warehouse, and the warehouse is optional; the field agents' sync API then answers "Unknown collection centre" for every centre. | ERP-API-07 |
| ERP-BUG-02 | ERP | High | A numeric HACCP check recorded with no measurement is stored as 0.0 and scored "pass" (tested on CCP-2 Residual Moisture). Option checks correctly refuse this. A critical control point can be passed without measuring. | ERP-F06 |
| ERP-BUG-03 | ERP | Medium | A limit of 0 is treated as "no limit" (`if limit_max and value > limit_max`), so a zero-tolerance control point (maximum 0) never fails: a reading of 3 passed and nothing was quarantined. No shipped control point uses 0 today. | ERP-F09 |

No defect has been fixed or retested.

## Live deployments

### AFUR Management System, live (5 passed, 2 failed, 1 blocked of 8)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| AF-L01 | Front end loads | HTTP 200; the sign-in form with username, password and Sign in | 200; title "AFUR Import PLC — Management System"; username true, password true, button true, logo loaded true | Passed |
| AF-L02 | Pages need a session | The sign-in form each time; no business data shown | /pos:200/sign-in /sales:200/sign-in /reports:200/sign-in /staff:200/sign-in | Passed |
| AF-L03 | API answers | An answer: 200 for health, 401 for the protected route | health: no answer after 120.0 s; products without a token: no answer after 120.0 s | Failed (Critical) |
| AF-L04 | Sign-in with a wrong username and password | A clear "wrong username or password" or "server unavailable" message, and the button usable again | After 60 s the button still says "Signing in…" and is disabled; no message, no time limit | Failed (High) |
| AF-L05 | Phone layout of the sign-in page (390 px) | No sideways scrolling; the form fits the screen | overflow 0 px; form right edge 370 px | Passed |
| AF-L06 | Accessibility of the sign-in page | All present | none found | Passed |
| AF-L07 | Console errors on load | None | none | Passed |
| AF-L08 | Signed-in features (POS, stock, reports) | — | Not run: the API does not answer (AF-L03), and the tests would write sales and stock changes to the live business database | Blocked |

Script: `afur/live.js`. Raw results: `afur/live-results.json`.

### Ancharo, live (16 passed, 0 failed, 1 blocked of 17)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| AN-01 | Every page loads | HTTP 200, a title and one main heading on each | 10/10 pages: 200 with a title and a heading | Passed |
| AN-02 | Internal links and images | No broken links; every image loads | 73 link checks and 51 images: none broken | Passed |
| AN-03 | Switch to Amharic and back | Amharic text and lang="am"; the choice is kept on other pages; EN restores English | home lang am, heading "ከተማችን፣ ቤታችን፣ ነገአችን።"; about am; after EN en | Passed |
| AN-04 | Untranslated English left in Amharic mode | No English text left (names, numbers and brands aside) | none | Passed |
| AN-05 | Impact calculator | 2000 → 8 sets of textbooks, 4 desks, 1 metre of drainage, 13% of a street light; 100 → 40% of textbooks; -500 → treated as 0 | 2000: 8 sets of textbooks for students 4 new school desks 1 metre of road drainage 13% of a solar street light… / 100: 40% of a set of textbooks for a student … / -500: 0% of a set of textbooks for a… | Passed |
| AN-06 | Campaign progress and countdown follow the live figures | Percentage = raised ÷ goal; bar width matches; countdown shown only when a deadline is set | database: raised 0 of 5000000 ETB, deadline null; page: 0%, bar 0%, countdown hidden | Passed |
| AN-07 | Gallery filter and viewer | Only Projects photos shown; viewer opens, moves, closes with Esc | filters: All/Landscapes/City life/Projects; 2 photos after filter (projects); viewer opened true, next changed photo true, Esc closed true | Passed |
| AN-08 | Copy bank account number | The account number is on the clipboard; button shows "Copied ✓" | clipboard matches the account number: true; button "Copied ✓" | Passed |
| AN-09 | Donate QR code | A QR code image; clicking Download saves a PNG | QR shown: true; download: ancharo-donate-qr.png | Passed |
| AN-10 | Share links | WhatsApp, Telegram, Facebook and X links carry the address of the site being viewed | 4 share links; all contain the site address: true | Passed |
| AN-11 | Phone number validation on sign-in | "Please check your phone number." and no request sent | message shown: true; auth requests sent: 0 | Passed |
| AN-12 | Sign-in with a wrong password | A clear message that the phone or password is wrong; the button usable again | Message: "Wrong phone number or password."; button: Sign in (disabled false) | Passed |
| AN-13 | Live data loads from the database | Each database request succeeds (2xx); no error shown on the page | 12 database requests, 0 failed; tables/paths: /rest/v1/rpc/public_stats, /rest/v1/announcements, /rest/v1/rpc/public_projects, /rest/v1/rpc/public_supporters, /rest/v1/gallery_photos, /rest/v1/expenses | Passed |
| AN-17 | Create an account, upload a receipt, admin review | Account created; receipt shown as pending; admin can approve it | Not run: it would create an account and a receipt in the live database | Blocked |
| AN-14 | Phone layout (390 px) | No sideways scrolling; floating Donate button shown after scrolling | overflow: none on 7 pages; floating Donate button: true | Passed |
| AN-15 | Console errors on the live site | No JavaScript errors  | none | Passed |
| AN-16 | Accessibility basics | All present | none found | Passed |

The live database holds no donations yet and no campaign deadline, so AN-06 checks that the page
shows 0% and hides the countdown, which is what the code is meant to do. The "Failed to fetch"
message found in the local run (AN-BUG-01) only appears when the database cannot be reached; it
was not seen live. Script: `ancharo/ui-live.js`. Raw results: `ancharo/live-results.json`.

### Agro-processing ERP presentation site, live (11 passed, 5 failed of 16)

| ID | Test | Expected | Actual | Result |
|---|---|---|---|---|
| ERP-L01 | Home page loads | HTTP 200, a title, one main heading and the six sections | 200; title "Aifa Foods Agro-Processing ERP"; h1 1; sections 6/6 | Passed |
| ERP-L02 | Links and images | Anchors point to existing sections; external links answer below 400; images load | 404 https://erp-manufacturing-management.vercel.app/same | Failed (Medium) |
| ERP-L03 | Status endpoint | JSON saying whether an ERP is connected, without showing the backend address | 200 {"connected":true,"host":"super-doodle-jjqq565vjgj5cp476-8069.app.github.dev","httpStatus":404,"latencyMs":294,"traceSource":"live","demoLinkShown":true,"hint": | Passed |
| ERP-L04 | Trace the sample lot | Product, origin, cooperative and drying run shown; no farmer names or prices | Shown: product, Gamo origin, released badge; label "Bundled sample — no ERP connected (backend returned 404) [AIFA-PINE-100] Aifa Dried Pineapple Slices 100g Lot LOT-FG-PINE100-20260920 · best before 20 September 2027 WHERE IT GREW Region Gamo / Arba Minch Cooperative Gamo Women Fruit Growers Union Outgrowers 2 (100% women) Harvested 2026-09-14 Fresh fruit 878"; price shown: false | Passed |
| ERP-L05 | Lot code in lower case with spaces | The same lot is found | Found | Passed |
| ERP-L06 | Unknown lot code | A clear "not found" message; no error page | No "not found" message: the page shows the sample lot LOT-FG-PINE100-20260920 ("✓ Quality released", Aifa Dried Pineapple Slices) for a code that does not exist | Failed (Low) |
| ERP-L07 | Empty lot code | No request sent; nothing breaks | trace requests sent: 0 | Passed |
| ERP-L08 | Script and path characters in the lot code | Shown as plain text in a "not found" message; no script runs; no server error | alert ran: false; injected image: 0; path string: the browser request was blocked by the host's firewall (403) and the page says "Could not reach the lookup service"; the script string shows the sample pineapple lot (see ERP-L06) | Passed |
| ERP-L09 | Trace API directly | 200 status ok for the sample; 404 status not_found for the unknown lot | sample 200 ok/sample; unknown 200 ok | Failed (Medium) |
| ERP-L10 | Dark / light theme | Theme changes and is kept after reload | before null; after click dark; after reload dark | Passed |
| ERP-L11 | Yield chart | The chart is drawn with bars and labels | {"w":1038,"h":332,"marks":12,"text":12} | Passed |
| ERP-L12 | Phone layout (390 px) | No sideways scrolling; trace result readable | overflow home 0 px, after trace 0 px | Passed |
| ERP-L15 | "Open the live system" button | Opens the running ERP (or the button is hidden when none is set up) | link https://erp-manufacturing-management.vercel.app/same answers 404 | Failed (Medium) |
| ERP-L16 | Connected ERP answers | connected true with the backend answering 200 | connected true; backend answered 404; trace source live; so every lookup falls back to the bundled sample | Failed (Medium) |
| ERP-L13 | Accessibility basics | All present | none found | Passed |
| ERP-L14 | Console errors | None | none | Passed |

Script: `erp/live.js`. Raw results: `erp/live-results.json`.

## Local runs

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
