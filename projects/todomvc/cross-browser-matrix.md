# Cross-browser and device matrix

**Legend:** ✅ Pass · ❌ Fail (bug ID) · 🤖 automated · 👤 manual · ⬜ not yet run

| Platform | Browser / engine | Viewport | How | Core flows (31 TCs) | Known bugs reproduced | Notes |
|---|---|---|---|---|---|---|
| Linux desktop | Chromium 158 | 1280×720 | 🤖 + 👤 | ✅ 31/31 | BUG-001 to BUG-005, 007, 008 | Main test environment |
| Android (emulated) | Chromium, Pixel 7 profile | 412×915, touch | 🤖 | ✅ 31/31 | Same as desktop, plus BUG-006 | Emulation, not a real device |
| Phone (emulated) | Chromium, touch | 390×844 | 👤 | ✅ smoke | BUG-006 | Screenshot in `evidence/` |
| Any (CI) | Firefox | 1280×720 | 🤖 GitHub Actions | ⬜ see CI run | — | `npm run test:all-browsers` |
| Any (CI) | WebKit (Safari engine) | 1280×720 | 🤖 GitHub Actions | ⬜ see CI run | — | |
| iPhone 13 (emulated, CI) | WebKit | 390×664, touch | 🤖 GitHub Actions | ⬜ see CI run | — | |
| Windows 11 | Chrome / Edge | _your screen_ | 👤 | ⬜ | | _Fill in on your own PC_ |
| Android phone | Chrome | _model_ | 👤 | ⬜ | | _Fill in on your own phone_ |
| iPhone / iPad | Safari | _model_ | 👤 | ⬜ | | _Fill in if you have access_ |

## Why emulation isn't enough
Emulation checks layout, viewport size and touch events, but not the real browser engine on the device, OS keyboards, autocorrect (which matters for BUG-001: phone keyboards may insert a curly ’ instead of '), or real hover behaviour (BUG-006). Results from emulation are labelled as such and are never reported as real-device results.

## Mobile-specific checks (manual)
- [ ] The on-screen keyboard's **Go/Enter** key adds a todo
- [ ] Double-tap on a title opens edit mode (and doesn't just zoom the page)
- [ ] Autocorrect's curly apostrophe (’) displays correctly (it shouldn't trigger BUG-001, which affects the straight ' only)
- [ ] Rotating portrait ↔ landscape keeps the list readable
- [ ] Filter links are large enough to tap (at least 24×24 CSS px, WCAG 2.5.8)
