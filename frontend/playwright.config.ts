import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  timeout: 30000,
  webServer: {
    command: "bash -lc 'kill $(lsof -tiTCP:3000 -sTCP:LISTEN 2>/dev/null) $(lsof -tiTCP:8000 -sTCP:LISTEN 2>/dev/null) 2>/dev/null || true; cd ../backend && python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000 & npm run dev -- --hostname 127.0.0.1 --port 3000'",
    url: 'http://127.0.0.1:3000',
    reuseExistingServer: false,
    timeout: 60000
  },
  use: {
    baseURL: 'http://127.0.0.1:3000',
    trace: 'on-first-retry'
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } }
  ]
});
