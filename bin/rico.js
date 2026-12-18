#!/usr/bin/env node
// Launcher of the npm package: Rico itself is the Python script next to this folder.
"use strict";
const { spawnSync } = require("child_process");
const path = require("path");

const script = path.join(__dirname, "..", "rico");
const candidates = process.platform === "win32" ? ["py", "python", "python3"] : ["python3", "python"];

function version(cmd) {
  const r = spawnSync(cmd, ["-c", "import sys; print('%d.%d' % sys.version_info[:2])"], { encoding: "utf8" });
  if (r.status !== 0 || !r.stdout) return null;
  const [major, minor] = r.stdout.trim().split(".").map(Number);
  return { major, minor };
}

const python = candidates.find((cmd) => {
  const v = version(cmd);
  return v && (v.major > 3 || (v.major === 3 && v.minor >= 9));
});

if (!python) {
  console.error("Rico needs Python 3.9 or later (python3) on the PATH. Install it, then run this command again.");
  process.exit(1);
}

// UTF-8 for every file and for the terminal: Windows would otherwise read and write in its local code page
const env = { ...process.env, PYTHONUTF8: "1", PYTHONIOENCODING: "utf-8" };
const r = spawnSync(python, [script, ...process.argv.slice(2)], { stdio: "inherit", env });
if (r.error) {
  console.error(`Could not start Rico: ${r.error.message}`);
  process.exit(1);
}
process.exit(r.status === null ? 1 : r.status);
