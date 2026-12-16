// Playwright configuration for the PaySim API and UI tests.
// The simulator is started automatically (webServer) in test mode, so every run starts from a clean database.
const { defineConfig, devices } = require('@playwright/test');

const VERSION = process.env.SIM_VERSION || '1.1';
const PORT = Number(process.env.SIM_PORT || (VERSION === '1.0' ? 8791 : 8790));
const BASE_URL = `http://127.0.0.1:${PORT}`;

module.exports = defineConfig({
  testDir: './tests',
  timeout: 15_000,
  expect: { timeout: 5_000 },
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: 0, // a payment test that only passes on retry is a finding, not noise
  workers: process.env.CI ? 2 : 4,
  globalSetup: require.resolve('./fixtures/global-setup.js'),
  reporter: [
    ['list'],
    ['html', { open: 'never', outputFolder: `playwright-report/v${VERSION}` }],
    ['json', { outputFile: `results/results-v${VERSION}.json` }],
  ],
  use: {
    baseURL: BASE_URL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'off',
  },
  projects: [
    { name: 'api', testDir: './tests/api' },
    { name: 'ui', testDir: './tests/ui', use: { ...devices['Desktop Chrome'] } },
  ],
  webServer: {
    command: `python3 ../labs/payment-sim/server.py`,
    url: `${BASE_URL}/health`,
    env: { SIM_VERSION: VERSION, PORT: String(PORT), SIM_TEST_MODE: '1' },
    reuseExistingServer: false,
    timeout: 20_000,
  },
  metadata: { simVersion: VERSION },
});
