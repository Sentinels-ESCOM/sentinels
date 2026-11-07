import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/desbordamiento",
  timeout: 30000,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: 1,
  use: {
    baseURL: "http://localhost:3000",
    trace: "on-first-retry",
    channel: process.env.CI ? undefined : "chrome",
  },
  webServer: {
    command: "npm run build && npm run start",
    port: 3000,
    reuseExistingServer: !process.env.CI,
    timeout: 120000,
    env: {
      NEXT_PUBLIC_SUPABASE_URL: "http://localhost:54321",
      NEXT_PUBLIC_SUPABASE_ANON_KEY: "anon-key-mock-para-prueba-sin-desbordamiento",
      NEXT_PUBLIC_API_URL: "http://localhost:8000",
    },
  },
});
