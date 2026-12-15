# Browser and Device Compatibility Matrix

> Only combinations that were actually executed are marked Pass. Emulation is labelled.

| Application | Browser / Device | Test Area | Result | Evidence |
|---|---|---|---|---|
| 5C Mentorship | Chromium (Chrome engine), desktop | Sign-up, login, forgot password, navigation, profile, programs, public pages (74 tests) | ✅ Pass | Nightly Regression, 14 Dec 2026 |
| 5C Mentorship | Firefox, desktop | Same browser regression suite (53 tests) | ✅ Pass | Nightly Regression, 14 Dec 2026 |
| 5C Mentorship | WebKit (Safari engine), desktop | Same browser regression suite (53 tests) | ✅ Pass | Nightly Regression, 14 Dec 2026 |
| 5C Mentorship | Microsoft Edge, desktop | Critical path: sign-up → pay → session → review (E2E-035) | ✅ Pass | Workbook run 13 Oct 2026; `edge-*.png` |
| 5C Mentorship | Chromium + WebKit, desktop | Critical path E2E-035, same saved data compared | ✅ Pass | `chromium-*.png`, `webkit-*.png` |
| 5C Mentorship | WebKit (Safari engine), desktop | **Browser-specific bug DEF-035-01:** Firebase Messaging raised an uncaught "messaging/unsupported-browser" error on every page load (Safari has no web push); WebKit could not finish step 1 | ❌ Medium → ✅ fixed, retested (WebKit passed E2E-035) | `tests/workbook/results/E2E-035.md` |
| 5C Mentorship | Firefox, desktop | Critical path E2E-035 | ⚠️ Blocked in that run (decision #35) | Covered by the nightly suite since |
| 5C Mentorship | iPhone 13 390×844 · Pixel 5 393×851 · iPad Mini 768×1024 (emulated) | Layout, no horizontal scroll, touch targets ≥ 44 px, text ≥ 12 px, mobile menu, dashboard | ✅ Pass | Nightly Regression, 14 Dec 2026 |
| 5C Mentorship | Phones 412 / 375 / 360 / 320 px (emulated) | Full journey by tapping (E2E-034) | ❌ 7 defects → ✅ Pass after fixes | `assets/evidence/5c/bugs/`, `mobile/` |
| 5C Mentorship (live) | Chromium 1366 / 768 / 390 px | Home page smoke: loads (HTTP 200), no JS errors, no horizontal scroll | ✅ Pass | `assets/evidence/live/5c-*.png`, 15 Dec 2026 |
| Yora Beauty (live) | Chromium 1366 / 768 / 390 px | Landing/sign-up smoke: loads (HTTP 200), no JS errors, no horizontal scroll | ✅ Pass | `assets/evidence/live/yora-*.png`, 15 Dec 2026 |
| PaySure | Chromium desktop 1440×900 + iPhone 13 emulation | 20 browser checks (Phase 1) | ✅ Pass | `PHASE_1_TEST_REPORT.md`, Dec 2026 |
| Any | Real Android phone / real iPhone | — | ⬜ Not yet documented | To do: record a short session on my own phone |
