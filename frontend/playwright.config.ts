import { defineConfig } from "@playwright/test";
const origin = "http://127.0.0.1:3197";
export default defineConfig({
  testDir: "tests",
  testMatch: "*.spec.ts",
  workers: 1,
  reporter: "list",
  webServer: {
    command: "npm run start -- -p 3197",
    url: origin,
    timeout: 30000,
  },
  use: {
    baseURL: origin,
    channel: "chrome",
    permissions: ["clipboard-read", "clipboard-write"],
    viewport: { width: 1440, height: 960 },
  },
});
