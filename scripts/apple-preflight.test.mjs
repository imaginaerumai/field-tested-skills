// Behavior test: runs the real apple-preflight script against fake Apple tools on PATH.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, chmodSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SCRIPT = fileURLToPath(new URL("../skills/apple/apple-preflight/scripts/apple-preflight", import.meta.url));
const UDID = "A12AEE4A-DC30-4E4D-9CC8-9AE7533F6C2E";

function world({ dev, devices = "", identities = 0, otherBuilds = 0, deviceHub = true }) {
  const root = mkdtempSync(join(tmpdir(), "preflight-"));
  const bin = join(root, "bin");
  mkdirSync(bin);
  const devDir = dev ?? join(root, "Xcode.app/Contents/Developer");
  if (deviceHub) mkdirSync(join(root, "Xcode.app/Contents/Applications/DeviceHub.app"), { recursive: true });
  const tool = (name, body) => { writeFileSync(join(bin, name), `#!/bin/sh\n${body}\n`); chmodSync(join(bin, name), 0o755); };
  tool("xcode-select", `echo "${devDir}"`);
  tool("xcodebuild", `echo "Xcode 27.2"; echo "Build version 27B52"`);
  tool("xcrun", `printf '%s\\n' "${devices}"`);
  tool("security", `echo "     ${identities} valid identities found"`);
  tool("pgrep", otherBuilds ? `i=0; while [ $i -lt ${otherBuilds} ]; do echo 1$i; i=$((i+1)); done` : "exit 1");
  return { PATH: `${bin}:/usr/bin:/bin`, HOME: root };
}

const run = (env, ...args) => {
  const r = spawnSync("bash", [SCRIPT, ...args], { env, encoding: "utf8" });
  return { code: r.status, out: r.stdout };
};
const line = (out, check) => out.split("\n").find((l) => l.includes(` ${check} `) || l.endsWith(` ${check}`)) ?? "";

test("healthy Xcode 27 machine passes and names the simulator UDID and Device Hub", () => {
  const env = world({ devices: `    Apple Vision Pro (${UDID}) (Shutdown) `, identities: 2 });
  const { code, out } = run(env, "--platform", "visionos");
  assert.equal(code, 0);
  assert.match(line(out, "simulator"), new RegExp(`PASS .*id=${UDID}`));
  assert.match(out, /PASS  simulator-ui Device Hub/);
  assert.match(out, /ready for visionos/);
});

test("Command Line Tools selected is a blocking failure with the exact fix", () => {
  const env = world({ dev: "/Library/Developer/CommandLineTools", devices: `iPhone 17 (${UDID})` });
  const { code, out } = run(env);
  assert.equal(code, 1);
  assert.match(out, /FAIL  xcode .*Command Line Tools/);
  assert.match(out, /fix: sudo xcode-select -s \/Applications\/Xcode.app\/Contents\/Developer/);
});

test("missing runtime fails with the download command; parallel builds and no identity warn", () => {
  const env = { ...world({ devices: "", otherBuilds: 2, identities: 0 }), NODE_TLS_REJECT_UNAUTHORIZED: "0" };
  const { code, out } = run(env, "--platform", "visionos");
  assert.equal(code, 1);
  assert.match(out, /fix: xcodebuild -downloadPlatform visionOS/);
  assert.match(out, /WARN  builds .*2 other xcodebuild/);
  assert.match(out, /WARN  signing .*CODE_SIGNING_ALLOWED=NO/s);
  assert.match(out, /WARN  env .*NODE_TLS_REJECT_UNAUTHORIZED=0/);
});

test("bad usage exits 2", () => {
  assert.equal(run(world({}), "--platform", "android").code, 2);
  assert.equal(run(world({}), "--bogus").code, 2);
});
