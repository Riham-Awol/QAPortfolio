import { defineConfig, devices } from '@playwright/test';

/**
 * Default run: desktop Chromium + mobile Chromium (Pixel 7 emulation).
 * ALL_BROWSERS=1 adds Firefox, WebKit (Safari engine) and iPhone emulation —
 * this is what CI runs after `npx playwright install --with-deps`.
 */
const all = !!process.env.ALL_BROWSERS;

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: 'http://localhost:7002',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  webServer: {
    command: 'npm run serve:aut',
    url: 'http://localhost:7002',
    reuseExistingServer: !process.env.CI,
  },
  projects: [
    { name: 'desktop-chromium', use: { ...devices['Desktop Chrome'] }, testIgnore: /evidence/ },
    { name: 'mobile-chromium', use: { ...devices['Pixel 7'] }, testIgnore: /evidence/ },
    ...(all
      ? [
          { name: 'desktop-firefox', use: { ...devices['Desktop Firefox'] }, testIgnore: /evidence/ },
          { name: 'desktop-webkit', use: { ...devices['Desktop Safari'] }, testIgnore: /evidence/ },
          { name: 'mobile-webkit', use: { ...devices['iPhone 13'] }, testIgnore: /evidence/ },
        ]
      : []),
    // Captures the screenshots attached to the bug reports. Run with: npm run evidence
    { name: 'evidence', use: { ...devices['Desktop Chrome'] }, testMatch: /evidence\.spec\.ts/ },
  ],
});
