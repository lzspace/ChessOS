import { defineConfig } from 'playwright/test';

// Socket-free rendering/interaction test for restricted desktop sandboxes.
// API/ownership/persistence are independently covered against real FastAPI.
export default defineConfig({
  testDir: './tests', testMatch: 'knowledge_choices.spec.ts', workers: 1,
  use: { baseURL: 'http://chess.test', headless: true, ...(process.env.CHESS_TEST_BROWSER_CHANNEL ? { channel: process.env.CHESS_TEST_BROWSER_CHANNEL } : {}) },
});
