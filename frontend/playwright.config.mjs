import { defineConfig } from "@playwright/test";
import { existsSync } from "node:fs";
const win = process.platform === "win32";
const edge = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
export default defineConfig({
  testDir: "tests",
  testMatch: "*.spec.mjs",
  workers: 1,
  use: {
    baseURL: "http://127.0.0.1:18862",
    launchOptions: { executablePath: existsSync(edge) ? edge : undefined },
  },
  webServer: [
    {
      command:
        (win
          ? "..\\Backend\\.venv\\Scripts\\python.exe"
          : "../Backend/.venv/bin/python") + " tests/fixture_api.py",
      url: "http://127.0.0.1:18861/",
      timeout: 60000,
    },
    {
      command:
        "node node_modules/next/dist/bin/next start -H 127.0.0.1 -p 18862",
      url: "http://127.0.0.1:18862/",
      env: { API_BASE_URL: "http://127.0.0.1:18861", COOKIE_SECURE: "false" },
      timeout: 60000,
    },
  ],
});
