import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  timeout: 120_000,
  expect: { timeout: 30_000 },
  fullyParallel: false,
  workers: 1,
  globalSetup: "./tests/global-setup.ts",
  use: {
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 2,
  },
});
