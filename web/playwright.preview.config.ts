import { defineConfig } from 'playwright/test';

// Uses a Vite server and a course-only fixture; no application DB.
// Prepare with: .venv/bin/python scripts/prepare_ui_preview.py
export default defineConfig({
  testDir: './tests', testMatch: ['knowledge_design.spec.ts', 'personal_focus.spec.ts', 'guided_course.spec.ts'], workers: 1,
  use: { baseURL: 'http://127.0.0.1:5173', headless: true,
    ...(process.env.CHESS_TEST_BROWSER_CHANNEL ? { channel: process.env.CHESS_TEST_BROWSER_CHANNEL } : {}) },
  webServer: { command: 'npm run dev -- --port 5173 --strictPort', url: 'http://127.0.0.1:5173', reuseExistingServer: true },
});
