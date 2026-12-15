# Bug reports — live web apps (15 Dec 2026)

Real bugs found in the test cycle on the live sites and in CI logs. All 7 are open and will be retested once fixed.

| ID | App | Title | Severity | Priority |
|---|---|---|---|---|
| [BUG-01](#bug-01) | BevSupply | Sign-in always fails with "Internal server error": every API call that reads the database returns HTTP 500 | Critical | P1 |
| [BUG-02](#bug-02) | BevSupply | Bulk-tier prices are advertised on the product page but never charged | High | P2 |
| [BUG-03](#bug-03) | TaskFlow | CI pipeline has failed on every push since 10 Dec 2026: the test encryption key is the wrong length, so E2E and Docker checks never run | Medium | P2 |
| [BUG-06](#bug-06) | BrandAI | CI is red although all 390 tests pass: the Docker build copies a public/ folder that does not exist | Medium | P3 |
| [BUG-07](#bug-07) | CineVault | Home page sometimes throws React error #418 (hydration mismatch) | Low | P3 |
| [BUG-04](#bug-04) | BevSupply | Two product photos are broken (Isotonic Sports Blue 500ml, Sparkling Grape 275ml) | Low | P3 |
| [BUG-05](#bug-05) | BevSupply | Home page is 4 px wider than a 390 px window, so it can be scrolled sideways | Low | P4 |

---

## BUG-01

**Sign-in always fails with "Internal server error": every API call that reads the database returns HTTP 500**

| Field | Value |
|---|---|
| Application | BevSupply |
| Severity | Critical |
| Priority | P1 |
| Status | Open — reported to developer |
| Environment | Production · https://e-commerce-frontend-eta-lac.vercel.app · API https://bevsupply-api.onrender.com · 15 Dec 2026 |
| Browser / device | Chromium 158, Windows-size desktop 1366×900; reproduced from the API with plain HTTP requests |
| Preconditions | Signed out. Any e-mail address (registered or not). |

**Steps to reproduce**

1. Open /login
2. Enter any e-mail and password (e.g. qa.nobody@example.com / WrongPass123!)
3. Click Sign in

**Expected result:** Signed in, or a clear message such as "Incorrect e-mail or password" (HTTP 401)

**Actual result:** Red banner "Internal server error". The API returns HTTP 500 for /api/auth/login, /api/products, /api/categories and /api/coupons/validate, while /api/health still answers 200 OK.

**Notes / impact:** Requests rejected before the database (validation → 400, missing token → 401) behave correctly, so the fault is in the database connection on the API server. The storefront hides it by falling back to its built-in catalogue, so the shop looks normal until someone tries to sign in, which means no customer can place an order. Suggest also making /api/health check the database.

**Evidence**

![Sign-in page after submitting: "Internal server error"](../../../assets/evidence/bevsupply/E-10-login-wrong.jpg)  
_Sign-in page after submitting: "Internal server error"_


---

## BUG-02

**Bulk-tier prices are advertised on the product page but never charged**

| Field | Value |
|---|---|
| Application | BevSupply |
| Severity | High |
| Priority | P2 |
| Status | Open — reported to developer |
| Environment | Production · https://e-commerce-frontend-eta-lac.vercel.app · 15 Dec 2026 |
| Browser / device | Chromium 158, desktop 1366×900 |
| Preconditions | Signed out (cart works without an account). Product: Classic Cola 330ml Can (tiers: 6+ $0.50, 48+ $0.48, 240+ $0.45). |

**Steps to reproduce**

1. Open /product/classic-cola-330ml-can
2. Set quantity to 47 and note the subtotal
3. Set quantity to 48 and note the subtotal
4. Click Add to cart and open the cart

**Expected result:** 47 units = $23.50 (47 × $0.50); 48 units = $23.04 (48 × $0.48) on the product page and in the cart

**Actual result:** 48 units = $24.00 on the product page and $24.00 in the cart: the 48+ tier price is never applied (same for 240+).

**Notes / impact:** Customers are shown a wholesale discount they do not get, and pay more than the price on the page. In the code the tier table is only displayed: the subtotal (ProductDetail.tsx) and the cart total (store/cart.ts) both use the base unit price.

**Evidence**

![Product page: 48 units, tier says $0.48, subtotal still $24.00](../../../assets/evidence/bevsupply/E-14-bulk-tier-48.jpg)  
_Product page: 48 units, tier says $0.48, subtotal still $24.00_

![Cart: 48 units charged at $0.50 = $24.00](../../../assets/evidence/bevsupply/E-18-cart-48-units.jpg)  
_Cart: 48 units charged at $0.50 = $24.00_


---

## BUG-03

**CI pipeline has failed on every push since 10 Dec 2026: the test encryption key is the wrong length, so E2E and Docker checks never run**

| Field | Value |
|---|---|
| Application | TaskFlow |
| Severity | Medium |
| Priority | P2 |
| Status | Open — reported to developer |
| Environment | GitHub Actions · workflow CI · run 49236596441 on main (commit 02e66e3), 14 Dec 2026 |
| Browser / device | ubuntu-latest runner, Node 22, PostgreSQL 16 |
| Preconditions | Any push to the repository |

**Steps to reproduce**

1. Push a commit (or open the latest CI run)
2. Open the test job → step "Unit and integration tests"

**Expected result:** 165/165 unit and integration tests pass; the E2E and Docker jobs then run

**Actual result:** 161 passed, 4 failed (two-factor authentication and secret encryption tests): "Error: ENCRYPTION_KEY must be 32 bytes (base64 or 64 hex characters)." The e2e and docker jobs are skipped. All 31 CI runs on main since 10 Dec 2026 are red.

**Notes / impact:** The value in .github/workflows/ci.yml (ci-only-not-a-secret-ci-only-not-a-secret==) decodes to 30 bytes, not 32. This is a test-setup problem, not a product bug, but it means regressions currently reach production without the automated safety net. Fix: generate the CI key with openssl rand -base64 32.

**Evidence:** [GitHub Actions run](https://github.com/Riham-Awol/Task-Management-System/actions/runs/49236596441)


---

## BUG-06

**CI is red although all 390 tests pass: the Docker build copies a public/ folder that does not exist**

| Field | Value |
|---|---|
| Application | BrandAI |
| Severity | Medium |
| Priority | P3 |
| Status | Open — reported to developer |
| Environment | GitHub Actions · workflow CI · run 49236481626 (commit 67f292e), 14 Dec 2026 |
| Browser / device | ubuntu-latest runner, Docker Buildx |
| Preconditions | Any push to the repository |

**Steps to reproduce**

1. Open the latest CI run
2. Check the test job, then the docker job → step "Build the production image"

**Expected result:** Tests pass and the production image builds, so the run is green

**Actual result:** Tests all pass (unit 193/193, integration 150/150, Playwright E2E 47 passed), but the Docker build fails: "/app/public": not found. Every CI run in the visible history is red for this reason, so a real test failure would not stand out.

**Notes / impact:** The Dockerfile has COPY --from=build /app/public ./public, but the repository has no public/ folder. Fix: add an empty public/.gitkeep, or remove that line.

**Evidence:** [GitHub Actions run](https://github.com/Riham-Awol/BrandAI/actions/runs/49236481626)


---

## BUG-07

**Home page sometimes throws React error #418 (hydration mismatch)**

| Field | Value |
|---|---|
| Application | CineVault |
| Severity | Low |
| Priority | P3 |
| Status | Open — reported to developer |
| Environment | Production · https://cinevault-sigma-gold.vercel.app · 15 Dec 2026 |
| Browser / device | Chromium 158, desktop 1366×900, fresh browser profile each time |
| Preconditions | Signed out, empty cache |

**Steps to reproduce**

1. Open the home page in a fresh browser
2. Watch the console
3. Repeat 8 times

**Expected result:** No JavaScript errors

**Actual result:** "Minified React error #418" on 2 of 8 loads: the HTML from the server did not match what React rendered in the browser. The page still looks right to the user.

**Notes / impact:** Intermittent, so I recorded the rate (2/8). Typical causes are values that differ between server and browser, such as the current time or a random pick for the rotating hero. React throws away the server HTML and re-renders, which costs load time. Cause not confirmed yet.

**Evidence**

![Home page (the error is in the console, not visible on screen)](../../../assets/evidence/cinevault/C-01-home.jpg)  
_Home page (the error is in the console, not visible on screen)_


---

## BUG-04

**Two product photos are broken (Isotonic Sports Blue 500ml, Sparkling Grape 275ml)**

| Field | Value |
|---|---|
| Application | BevSupply |
| Severity | Low |
| Priority | P3 |
| Status | Open — reported to developer |
| Environment | Production · https://e-commerce-frontend-eta-lac.vercel.app · 15 Dec 2026 |
| Browser / device | Chromium 158; seen at every screen size tested |
| Preconditions | — |

**Steps to reproduce**

1. Open /product/isotonic-sports-blue-500ml
2. Look at the main image and the thumbnails

**Expected result:** Product photo shown

**Actual result:** Empty white image area with only the alt text. The image addresses (images.unsplash.com/photo-1596803244897-… and photo-1625740822008-…) return 404. Also visible on the home page and product list.

**Notes / impact:** The thumbnail images also have empty alt text, so a screen reader user cannot tell them apart.

**Evidence**

![Product page with the broken photo](../../../assets/evidence/bevsupply/BUG-04-broken-product-image.jpg)  
_Product page with the broken photo_


---

## BUG-05

**Home page is 4 px wider than a 390 px window, so it can be scrolled sideways**

| Field | Value |
|---|---|
| Application | BevSupply |
| Severity | Low |
| Priority | P4 |
| Status | Open — reported to developer |
| Environment | Production · https://e-commerce-frontend-eta-lac.vercel.app · 15 Dec 2026 |
| Browser / device | Chromium 158, desktop browser window resized to 390×844. Not reproduced in emulated Pixel 7 / iPhone 13. |
| Preconditions | — |

**Steps to reproduce**

1. Open the home page in a 390 px wide window
2. Scroll to "Delivery coverage & routes"
3. Swipe or scroll sideways

**Expected result:** No horizontal scrolling

**Actual result:** The page moves 4 px sideways; the Zone A/B/C cards end at 394 px.

**Notes / impact:** Cosmetic, but sideways wobble is noticeable on touch screens.

**Evidence**

![390 px window scrolled sideways: white strip on the right](../../../assets/evidence/bevsupply/BUG-05-zone-cards-overflow-390.jpg)  
_390 px window scrolled sideways: white strip on the right_


---

### Severity scale used

- **Critical:** a core flow is impossible for all users (sign-in, payment, data loss).
- **High:** a core flow gives wrong results (e.g. the wrong price is charged) or blocks many users.
- **Medium:** a feature is broken but there is a workaround, or the problem is in the development process (CI).
- **Low:** cosmetic or minor; does not stop the user.
