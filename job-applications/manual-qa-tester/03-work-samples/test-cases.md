# Test cases — five live web apps (15 Dec 2026)

Real test cases, run against the live production sites. Every result below is from that run.

- **TaskFlow** (https://shi-task-management-system.vercel.app): 19 cases, 19 passed, 0 failed
- **BevSupply** (https://e-commerce-frontend-eta-lac.vercel.app): 18 cases, 12 passed, 6 failed
- **BrandAI** (https://brandai-app.vercel.app): 5 cases, 5 passed, 0 failed
- **CineVault** (https://cinevault-sigma-gold.vercel.app): 7 cases, 6 passed, 1 failed
- **Her Solution** (https://hersolution.vercel.app): 6 cases, 6 passed, 0 failed
- **Her Solution** was tested read-only: no report was submitted, and SOS and the silent alarm were not triggered, because they alert real responders.
- **Browser:** Chromium 158, desktop 1366×900 unless the case says otherwise (phones are emulated)
- **Scripts and raw results:** [`qa-runs/2026-12-15`](../../../qa-runs/2026-12-15/)


## TaskFlow

| ID | Scenario | Type | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| T-01 | Landing page loads | Smoke | Open / | Renders, no console errors | title "TaskFlow · Projects, tasks and finance for software teams", errors: 0 | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-01-landing.jpg) |
| T-02 | Log in with empty fields is blocked | Validation / negative | Click "Log in" with empty form | Validation message | Form uses its own validation: "Enter a valid email" and "Password is required" shown under the fields | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-02-empty-login.jpg) |
| T-03 | Wrong credentials show a generic error | Negative / security | Unknown email + wrong password | "Incorrect email or password." (does not reveal whether the email exists) | "Incorrect email or password." | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-03-login-wrong.jpg) |
| T-04 | Protected page redirects to login when signed out | Security / access | Open /o/northwind-digital/projects signed out | Redirect to /login | landed on /login | **Pass** | script log |
| T-05 | Forgot password does not reveal unknown emails | Security / negative | Request reset for unknown email | Neutral confirmation message | "If an account exists for that email, a reset link has been sent. The link works once and expires after an hour. / Nothing arrived? Check your spam folder, or try another email." | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-05-forgot.jpg) |
| T-06 | Registration rejects a weak password | Validation / boundary | Register with password "abc" | Error explaining the password rule; no account created | URL /register; "Password / Password must be at least 8 characters" | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-06-weak-password.jpg) |
| T-07 | Mobile layout (390 px) of landing and login | Responsive | Open / and /login at 390x844 | No horizontal scroll | landing: ok, login: ok | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-07-mobile-login.jpg) |
| T-08 | New user can register and lands on their workspace dashboard | Positive / E2E | Register name/email/strong password/workspace "QA Test Workspace" | Account + workspace created, signed in, dashboard shown | Redirected to /o/qa-test-workspace/dashboard?welcome=1; session cookie tf_session is HttpOnly, Secure, SameSite=Lax | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-08-after-register.jpg) |
| T-09 | Create project with empty name is blocked | Validation | Projects → New, submit with empty name | Error on "Project name", nothing created | URL /projects/new; Required; html5: "" | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-09-empty-project.jpg) |
| T-10 | Deadline earlier than start date is rejected | Boundary / negative | Start 2027-01-20, deadline 2027-01-10, submit | Validation error, project not created | URL /projects/new; Deadline must be after the start date | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-10-deadline-before-start.jpg) |
| T-11 | Negative budget is rejected | Boundary / negative | Budget "-500", submit | Validation error | URL /projects/new; Enter a valid non-negative amount (max 2 decimals) | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-11-negative-budget.jpg) |
| T-12 | Create a valid project; HTML in the name is shown as text | Positive + security (XSS) | Name "QA Smoke &lt;img src=x onerror=alert(1)&gt;", budget 1000, dates Jan–Feb 2027 | Project created; name displayed literally; no script runs | URL /projects/cmxoebp98001il008ue56zbg2; heading "QA Smoke &lt;img src=x onerror=alert(1)&gt;"; alert fired: false | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-12-project-created.jpg) |
| T-13 | User cannot open another organization's workspace | Security / multi-tenant | Signed in as QA user, open /o/northwind-digital/dashboard | Not found / no access; no data from that org | landed /o/northwind-digital/dashboard; "404  PAGE NOT FOUND This page got lost in the shuffle.  The link may be broken, the page may have moved, or your account" | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-13-other-tenant.jpg) |
| T-14 | Task due date earlier than start date is rejected | Boundary / negative | New task: start 2027-01-15, due 2027-01-05 | Validation error, task not created | dialog still open: true; Due date must be after the start date | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-14-task-dates.jpg) |
| T-15 | Negative estimated hours is rejected | Boundary / negative | New task: estimated hours -3 | Validation error | dialog still open: true; (no message) Value must be greater than or equal to 0. | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-15-negative-hours.jpg) |
| T-16 | Created task appears on the Kanban board | Positive | New task "QA: write login regression checklist", 4 h, submit | Dialog closes, card shows in its status column | card visible: true | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-16-task-on-kanban.jpg) |
| T-17 | Same task shows in Table view | Positive / UI | Switch view Kanban → Table | Task row present with same data | row visible: true | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-17-table-view.jpg) |
| T-18 | After signing out, the dashboard is no longer reachable | Security / session | User menu → Sign out, then open the dashboard URL | Redirected to /login | after sign-out: /login; dashboard URL → /login | **Pass** | [screenshot](../../../assets/evidence/taskflow/T-18-after-logout.jpg) |
| T-19 | Old session cookie stops working after sign-out | Security / session | Copy tf_session before sign-out, replay it afterwards in a fresh browser | Server rejects it → /login | replayed cookie → /login | **Pass** | script log |

## BevSupply

| ID | Scenario | Type | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| E-01 | Home page loads with navigation and featured products | Smoke | Open / | Page renders, no console errors, all images load | Page renders; 1 product image broken (Isotonic Sports Blue 500ml) | **Fail — BUG-04** | [screenshot](../../../assets/evidence/bevsupply/E-01-home.jpg) |
| E-02 | Search for "cola" returns only matching products | Positive | Type "cola" in header search, press Enter | Only cola products listed | URL /products?q=cola; 2 product links, non-matching: none | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-02-search-cola.jpg) |
| E-03 | Category filter "Water" shows only water products | Positive | Open /products?category=water | Only water products | 1 products: /product/alpine-spring-water-500ml | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-03-category-water.jpg) |
| E-04 | Product list API responds (checked in the browser network tab) | API / integration | Open /products, watch network | GET /api/products returns 200 | GET /api/products returns HTTP 500 {"message":"Internal server error"}; storefront silently falls back to its built-in catalogue | **Fail — BUG-01** | script log |
| E-05 | Add to cart updates the header cart badge | Positive | Product page "Classic Cola" → Add to cart | Cart badge increases | badge before "" after "6" | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-05-added-to-cart.jpg) |
| E-06 | Cart shows the added item with minimum quantity and correct subtotal | Calculation | Open /cart after E-05 | Classic Cola, qty 6 (minimum), subtotal $3.00 | Classic Cola ×6 at $0.50 = $3.00; tax 8% $0.24; delivery $12.50; total $15.74 (all correct) | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-06-cart.jpg) |
| E-07 | Cart persists after page reload | Positive / state | Reload /cart | Item still in cart | Item still present | **Pass** | script log |
| E-08 | Checkout while signed out | Negative / access | With item in cart, open /checkout (not signed in) | Asks to sign in, or shows checkout form; no payment possible without account details | URL /checkout; "Sign in to check out Your cart is saved. Sign in or create a free trade account to place your order and track delivery. Sign in Create account" | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-08-checkout-logged-out.jpg) |
| E-09 | Sign in with empty fields is blocked | Validation | Click "Sign in" with empty form | Browser validation on email | validation: "Please fill out this field." | **Pass** | script log |
| E-10 | Sign in with wrong credentials shows an error | Negative | Enter unknown email + wrong password, submit | Clear error message, stays on /login | Stays on /login, but message is "Internal server error" (the API returns HTTP 500 for every sign-in attempt) | **Fail — BUG-01** | [screenshot](../../../assets/evidence/bevsupply/E-10-login-wrong.jpg) |
| E-11 | Register rejects an invalid email | Validation | Enter "not-an-email", submit | Validation message, no account created | validation: "Please include an '@' in the email address. 'not-an-email' is missing an '@'." | **Pass** | script log |
| E-12 | Unknown URL shows a 404 page | Negative | Open /no-such-page-qa | "Page not found" with way back | "Page not found" | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-12-404.jpg) |
| E-13 | Layout in a 390 px wide window, and the mobile menu | Responsive | Open / at 390x844, open menu | No horizontal scroll, menu opens | Page scrolls 4 px sideways at 390 px in a narrowed desktop window (delivery-zone cards). Not reproduced in emulated Pixel 7 / iPhone 13. | **Fail — BUG-05** | [screenshot](../../../assets/evidence/bevsupply/BUG-05-zone-cards-overflow-390.jpg) |
| E-14 | Bulk price tier applies at the 48-unit boundary | Boundary / calculation | Classic Cola: set qty 47, then 48 (tiers: 6+ $0.50, 48+ $0.48) | 47 → $23.50 (47×0.50); 48 → $23.04 (48×0.48) | 47 → $23.50; 48 → $24.00 | **Fail — BUG-02** | [screenshot](../../../assets/evidence/bevsupply/E-14-bulk-tier-48.jpg) |
| E-15 | Quantity below the minimum order (6) is corrected | Boundary | Type 3 in quantity, leave the field | Quantity resets to 6 or an error is shown | field shows 6, subtotal $3.00 | **Pass** | script log |
| E-16 | Invalid discount code is rejected with a message | Negative | Cart → enter FAKECODE → Apply | Error message, total unchanged | message: "Invalid coupon code"; total $15.74 (before $15.74) | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-16-invalid-coupon.jpg) |
| E-17 | Valid code BEV10 reduces the order total | Calculation | Cart (6 × Classic Cola, $3.00) → BEV10 → Apply | Discount shown, total recalculated | "BEV10 applied": subtotal $3.00, coupon −$0.30, tax $0.22 (8% of $2.70), delivery $12.50, total $15.42 (correct) | **Pass** | [screenshot](../../../assets/evidence/bevsupply/E-17-coupon-bev10.jpg) |
| E-18 | Bulk tier price is used in the cart | Calculation | Product page qty 48 → Add to cart → open cart | Subtotal 48 × $0.48 = $23.04 | Cart subtotal $24.00 (48 × $0.50); tier ignored | **Fail — BUG-02** | [screenshot](../../../assets/evidence/bevsupply/E-18-cart-48-units.jpg) |

## BrandAI

| ID | Scenario | Type | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| B-01 | Landing page loads | Smoke | Open / | Renders; no JS errors; no broken images | title "Brand AI — Your AI Marketing Team"; JS errors 0; broken images 0 | **Pass** | [screenshot](../../../assets/evidence/brandai/B-01-landing.jpg) |
| B-02 | Sign in with empty form is blocked | Validation | Click "Sign in" with empty fields | Validation message, no request | "Enter your email address. / Enter your password." | **Pass** | script log |
| B-03 | Wrong credentials show a generic error | Negative / security | Unknown e-mail + wrong password | Generic error; stays on /login | URL /login; "Incorrect email or password." | **Pass** | [screenshot](../../../assets/evidence/brandai/B-03-login-wrong.jpg) |
| B-04 | Studio page requires sign-in | Security / access | Open /launch while signed out | Sign-in page shown | title "Sign in · Brand AI", URL /login?callbackUrl=%2Flaunch | **Pass** | script log |
| B-05 | Landing page at 390 px | Responsive | Open / at 390×844 | No sideways scroll | overflow 0px | **Pass** | [screenshot](../../../assets/evidence/brandai/B-05-mobile.jpg) |

## CineVault

| ID | Scenario | Type | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| C-01 | Home page loads with live movie rows | Smoke | Open / | Hero and rows load; posters load; no JavaScript errors | Page and TMDB posters load, but React error #418 (hydration mismatch: server HTML differs from the browser render) was thrown on 2 of 8 page loads. (archive.org thumbnails in the Free-to-Watch row were blocked by the test network and not checked.) | **Fail — BUG-07** | [screenshot](../../../assets/evidence/cinevault/C-01-home.jpg) |
| C-02 | Search "inception" finds the film | Positive | Search "inception" | Inception (2010) in the results | link to /movies/27205 found: true | **Pass** | [screenshot](../../../assets/evidence/cinevault/C-02-search.jpg) |
| C-03 | Movie details and "Where to Watch" for Ethiopia | Positive | Open Inception details | Title, rating, cast and region availability (ET default) | "Inception" shown: true; region text: "Where to watch" | **Pass** | [screenshot](../../../assets/evidence/cinevault/C-03-details.jpg) |
| C-04 | Trailer opens in a modal and closes with Esc | UI / accessibility | Click "Watch Trailer", then press Esc | Modal opens; Esc closes it | dialog opened: true; closed with Esc: true (YouTube video itself not loaded: blocked in the test network) | **Pass** | [screenshot](../../../assets/evidence/cinevault/C-04-trailer.jpg) |
| C-05 | Watchlist requires sign-in | Security / access | Open /watchlist signed out | Sign-in page shown | title "Sign in · CineVault" | **Pass** | script log |
| C-06 | Wrong credentials show a generic error | Negative / security | Unknown e-mail + wrong password | Generic error message | "Incorrect e-mail or password." | **Pass** | [screenshot](../../../assets/evidence/cinevault/C-06-login-wrong.jpg) |
| C-07 | Home page at 390 px | Responsive | Open / at 390×844 | No sideways scroll | overflow 0px | **Pass** | [screenshot](../../../assets/evidence/cinevault/C-07-mobile.jpg) |

## Her Solution

| ID | Scenario | Type | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| H-01 | App opens disguised as a calculator | Safety feature | Open / on a phone-size screen | Looks like a plain calculator; page title "Calculator" | title "Calculator"; keypad visible: true | **Pass** | [screenshot](../../../assets/evidence/hersolution/H-01-calculator-disguise.jpg) |
| H-02 | Calculator really calculates (disguise is convincing) | Positive | Type 12 + 30 = | Display shows 42 | display "42" | **Pass** | script log |
| H-03 | Wrong PIN does not unlock the app | Negative / security | Type 9999 = | Stays a calculator | calculator still shown: true | **Pass** | script log |
| H-04 | Demo PIN unlocks the support app | Positive | Type 1234 = | Support home "You are not alone." opens | unlocked: true | **Pass** | [screenshot](../../../assets/evidence/hersolution/H-04-unlocked.jpg) |
| H-05 | Unlocked app at 390 px | Responsive | After unlocking, check layout | No sideways scroll, no broken images, no JS errors | overflow 0px; broken images 0; JS errors 0 | **Pass** | script log |
| H-06 | Quick exit hides the app instantly | Safety feature | Tap "Quick exit" | The app is replaced at once by a neutral page | Page left immediately and navigated to www.google.com (a neutral site). Google itself could not load in the test network, so the screenshot shows the browser error page. | **Pass** | script log |
