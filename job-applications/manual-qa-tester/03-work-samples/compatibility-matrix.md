# Browser & device compatibility matrix (15 Dec 2026)

Only combinations that were actually run are listed as results. Phones and tablets are **emulated** in Chromium (screen size, touch, mobile user agent). This is not the same as testing on a real device.

| Application | Screen / device | Pages checked | Result |
|---|---|---|---|
| BevSupply | Desktop 1366×768 | 5 key pages: layout, JS errors, sideways scroll, images | Issues: 4 broken image(s) — BUG-04 |
| TaskFlow | Desktop 1366×768 | 3 key pages: layout, JS errors, sideways scroll, images | Pass |
| BevSupply | Desktop 1920×1080 | 5 key pages: layout, JS errors, sideways scroll, images | Issues: 4 broken image(s) — BUG-04 |
| TaskFlow | Desktop 1920×1080 | 3 key pages: layout, JS errors, sideways scroll, images | Pass |
| BevSupply | Tablet 768×1024 | 5 key pages: layout, JS errors, sideways scroll, images | Issues: 3 broken image(s) — BUG-04 |
| TaskFlow | Tablet 768×1024 | 3 key pages: layout, JS errors, sideways scroll, images | Pass |
| BevSupply | Pixel 7 (emulated) | 5 key pages: layout, JS errors, sideways scroll, images | Issues: 3 broken image(s) — BUG-04 |
| TaskFlow | Pixel 7 (emulated) | 3 key pages: layout, JS errors, sideways scroll, images | Pass |
| BevSupply | iPhone 13 (emulated in Chromium) | 5 key pages: layout, JS errors, sideways scroll, images | Issues: 3 broken image(s) — BUG-04 |
| TaskFlow | iPhone 13 (emulated in Chromium) | 3 key pages: layout, JS errors, sideways scroll, images | Pass |
| BevSupply | Small phone 320×640 | 5 key pages: layout, JS errors, sideways scroll, images | Issues: 3 broken image(s) — BUG-04 |
| TaskFlow | Small phone 320×640 | 3 key pages: layout, JS errors, sideways scroll, images | Pass |
| BevSupply | Desktop window resized to 390×844 | Home page | Fail — 4 px sideways scroll (BUG-05) |
| BrandAI | Desktop 1366×900, Pixel 7 (emulated), 390 px | Landing page | Pass |
| CineVault | Desktop 1366×900, Pixel 7 (emulated), 390 px | Home page | Issues — intermittent JS error (BUG-07) |
| Her Solution | Desktop 1366×900, Pixel 7 (emulated), 390 px | Calculator and unlocked home | Pass |
| All | Firefox, Safari (WebKit), Microsoft Edge | — | Not tested in this cycle |
| All | Real Android / iPhone devices | — | Not tested in this cycle |

**Browser:** Chromium 158 (Playwright 1.63). Chrome and Edge use the same engine, but Edge itself was not run.

**Next steps to complete the matrix:** run the same scripts in Firefox and WebKit (`npx playwright install firefox webkit`), then do a manual pass on one real Android phone and one iPhone.
