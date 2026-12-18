import assert from "node:assert/strict";
import { access, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { test } from "node:test";
import { startRun } from "./global-setup.ts";

test("starting and stopping another run leaves the first API and files intact", async () => {
  const first = await startRun();
  try {
    const markers = ["qdrant", "uploads"].map((name) => path.join(first.dir, name, "sentinel"));
    for (const file of markers) await writeFile(file, "owned by first run");

    const second = await startRun();
    try {
      assert.notEqual(first.dir, second.dir);
      assert.notEqual(first.url, second.url);
      await access(path.join(second.dir, "test.sqlite3"));
      assert.ok((await fetch(new URL("/ready", second.url))).ok);
    } finally {
      await second.stop();
    }

    await assert.rejects(access(second.dir), { code: "ENOENT" });
    await access(path.join(first.dir, "test.sqlite3"));
    for (const file of markers) assert.equal(await readFile(file, "utf8"), "owned by first run");
    assert.ok((await fetch(new URL("/ready", first.url))).ok);
  } finally {
    await first.stop();
  }
  await assert.rejects(access(first.dir), { code: "ENOENT" });
});
