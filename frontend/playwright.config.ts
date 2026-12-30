import { defineConfig } from "@playwright/test";
const testSecret = "b".repeat(64);
const origin = "http://127.0.0.1:3197";
export default defineConfig({
  testDir: "tests",
  testMatch: "*.spec.ts",
  workers: 1,
  reporter: "list",
  webServer: [
    {
      command:
        'cd .. && env -i PATH="$PATH" HOME=/tmp BRIEFREADY_PROXY_SECRET=' +
        testSecret +
        " APP_ENV=test DEBUG=false ENABLE_LEGACY_ROUTES=false CORS_ORIGINS='[]' DATABASE_URL='' GROQ_API_KEY='' LOGFIRE_TOKEN='' LOGFIRE_SEND_TO_LOGFIRE=false LANGSMITH_TRACING=false LANGSMITH_API_KEY='' .venv/bin/python -B -m uvicorn api.main:app --host 127.0.0.1 --port 8197 --no-access-log --no-proxy-headers",
      url: "http://127.0.0.1:8197/health",
      timeout: 30000,
    },
    {
      env: {
        BRIEFREADY_PROXY_SECRET: testSecret,
        BRIEFREADY_LOCAL_TEST: "1",
        BRIEFREADY_API_ORIGIN: "http://127.0.0.1:8197",
      },
      command: "npm run start -- -p 3197",
      url: origin,
      timeout: 30000,
    },
  ],
  use: {
    baseURL: origin,
    channel: "chrome",
    permissions: ["clipboard-read", "clipboard-write"],
    viewport: { width: 1440, height: 960 },
  },
});
