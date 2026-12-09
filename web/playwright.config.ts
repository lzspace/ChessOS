import { defineConfig } from 'playwright/test';

export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  workers: 1,
  timeout: 30000,
  use: { baseURL: 'http://127.0.0.1:5173', headless: true, trace: 'retain-on-failure',
    ...(process.env.CHESS_TEST_BROWSER_CHANNEL ? { channel: process.env.CHESS_TEST_BROWSER_CHANNEL } : {}) },
  webServer: [
    {
      command: '../.venv/bin/uvicorn tests.e2e_server:app --app-dir ../backend --host 127.0.0.1 --port 8000',
      url: 'http://127.0.0.1:8000/v1/health', reuseExistingServer: false,
      env: { PUBLIC_ORIGIN: 'http://127.0.0.1:5173', COOKIE_SECURE: 'false' },
    },
    { command: 'npm run dev -- --port 5173 --strictPort', url: 'http://127.0.0.1:5173', reuseExistingServer: false },
  ],
});
