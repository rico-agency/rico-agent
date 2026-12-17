#!/usr/bin/env node
// Launcher of the npm package: Rico itself is the Python script next to this folder.
"use strict";
const { spawnSync } = require("child_process");
const path = require("path");

const script = path.join(__dirname, "..", "rico");
const candidates = process.platform === "win32" ? ["py", "python", "python3"] : ["python3", "python"];

if (process.platform === "win32") {
  console.error("Rico installs symbolic links and is not supported on Windows. Use macOS, Linux or WSL.");
  process.exit(1);
}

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

const r = spawnSync(python, [script, ...process.argv.slice(2)], { stdio: "inherit" });
if (r.error) {
  console.error(`Could not start Rico: ${r.error.message}`);
  process.exit(1);
}
process.exit(r.status === null ? 1 : r.status);
