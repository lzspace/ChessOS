import { defineConfig } from 'playwright/test';

const apiPort = process.env.CHESS_E2E_API_PORT || '8000';

export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  workers: 1,
  timeout: 30000,
  use: { baseURL: 'http://127.0.0.1:5173', headless: true, trace: 'retain-on-failure',
    ...(process.env.CHESS_TEST_BROWSER_CHANNEL ? { channel: process.env.CHESS_TEST_BROWSER_CHANNEL } : {}),
    launchOptions: { executablePath: process.env.CHESS_E2E_BROWSER_PATH } },
  webServer: [
    {
      command: `../.venv/bin/uvicorn tests.e2e_server:app --app-dir ../backend --host 127.0.0.1 --port ${apiPort}`,
      url: `http://127.0.0.1:${apiPort}/v1/health`, reuseExistingServer: false,
      env: { PUBLIC_ORIGIN: 'http://127.0.0.1:5173', COOKIE_SECURE: 'false' },
    },
    { command: 'npm run dev -- --port 5173 --strictPort', url: 'http://127.0.0.1:5173', reuseExistingServer: false },
  ],
});
