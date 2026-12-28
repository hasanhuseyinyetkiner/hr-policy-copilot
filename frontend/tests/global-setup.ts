import { spawn, type ChildProcess } from "node:child_process";
import { mkdir, mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createServer, type ViteDevServer } from "vite";

const frontend = fileURLToPath(new URL("../", import.meta.url));
const root = path.resolve(frontend, "..");
const backend = path.join(root, "backend");

function apiURL(child: ChildProcess): Promise<string> {
  return new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error("API startup timed out")), 240_000);
    let log = "";
    child.once("error", reject);
    child.once("exit", (code, signal) => {
      clearTimeout(timeout);
      reject(new Error(`API exited during startup (${signal ?? code}): ${log}`));
    });
    child.stdout!.on("data", (chunk) => {
      log = (log + chunk).slice(-4096);
      const port = log.match(/API_READY:(\d+)\r?\n/)?.[1];
      if (port) {
        clearTimeout(timeout);
        resolve(`http://127.0.0.1:${port}`);
      }
    });
    child.once("close", () => clearTimeout(timeout));
  });
}

export async function startRun() {
  const dir = await mkdtemp(path.join(tmpdir(), "hr-policy-e2e-"));
  let web: ViteDevServer | undefined;
  let api: ChildProcess | undefined;

  async function stop() {
    try {
      await web?.close();
    } finally {
      if (api?.pid && api.exitCode === null && api.signalCode === null) {
        const child = api;
        const closed = new Promise<void>((resolve) => child.once("close", () => resolve()));
        child.kill();
        const force = setTimeout(() => child.kill("SIGKILL"), 5000);
        await closed;
        clearTimeout(force);
      }
      await rm(dir, { recursive: true, force: true, maxRetries: 3 });
    }
  }

  try {
    // Launch Python directly so we own the API process, not a shell or uv wrapper.
    const python = path.join(backend, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python");
    api = spawn(python, ["-m", "tests.e2e_server"], {
      cwd: backend,
      stdio: ["ignore", "pipe", "inherit"],
      env: {
        ...process.env,
        APP_ENV: "demo",
        API_HOST: "127.0.0.1",
        API_PORT: "0",
        ALLOW_NETWORK_BIND: "false",
        DATABASE_URL: `sqlite:///${path.join(dir, "test.sqlite3").replaceAll("\\", "/")}`,
        QDRANT_MODE: "local",
        QDRANT_PATH: path.join(dir, "qdrant"),
        EMBEDDING_BACKEND: "local",
        MODEL_DIR: path.join(root, "models", "all-MiniLM-L6-v2"),
        HF_HUB_OFFLINE: "1",
        DEMO_DATA_DIR: path.join(root, "data", "demo"),
        UPLOAD_DIR: path.join(dir, "uploads"),
        SEED_ON_STARTUP: "true",
        QDRANT_WAIT: "false",
      },
    });
    const target = await apiURL(api);
    const ready = await fetch(`${target}/ready`, { signal: AbortSignal.timeout(30_000) });
    if (!ready.ok) throw new Error(`API readiness failed: ${await ready.text()}`);

    web = await createServer({
      root: frontend,
      cacheDir: path.join(dir, "vite"),
      server: {
        host: "127.0.0.1",
        port: 0,
        proxy: { "/api": target, "/health": target, "/ready": target },
      },
    });
    await web.listen();
    const url = web.resolvedUrls?.local[0];
    if (!url) throw new Error("Vite did not bind a local URL");
    return { dir, url, stop };
  } catch (error) {
    try {
      await stop();
    } catch (cleanupError) {
      console.warn("Playwright cleanup also failed", cleanupError);
    }
    throw error;
  }
}

export default async function globalSetup() {
  await mkdir(path.join(root, "docs", "screenshots"), { recursive: true });
  const run = await startRun();
  process.env.PLAYWRIGHT_TEST_BASE_URL = run.url;
  return run.stop;
}
