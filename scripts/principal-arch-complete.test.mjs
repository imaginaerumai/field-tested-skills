// Behavior test: the worked example lints and exports; bad geometry is refused before anything is written.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readdirSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SKILL = fileURLToPath(new URL("../skills/architecture/principal-arch-complete/", import.meta.url));
const py = (...args) => spawnSync("python3", args, { encoding: "utf8" });

test("worked example lints, writes, and exports one SVG per view", () => {
  const out = mkdtempSync(join(tmpdir(), "arch-"));
  const build = py(join(SKILL, "assets/examples/example_build.py"), out);
  assert.equal(build.status, 0, build.stdout + build.stderr);
  assert.match(build.stdout, /lint ok/);
  const exp = py(join(SKILL, "scripts/export_drawio.py"), join(out, "architecture.drawio"), "--output", join(out, "svg"));
  assert.equal(exp.status, 0, exp.stderr);
  assert.deepEqual(readdirSync(join(out, "svg")).sort(), ["architecture-c1.svg", "architecture-c2.svg"]);
});

test("an arrow that ends off its target is refused and nothing is written", () => {
  const out = mkdtempSync(join(tmpdir(), "arch-bad-"));
  const script = join(out, "bad.py");
  writeFileSync(script, [
    "import sys",
    `sys.path.insert(0, ${JSON.stringify(join(SKILL, "scripts"))})`,
    "from drawio_kit import Page, write",
    "p = Page('c1', 'C1', 'Bad', 'test')",
    "p.node('a', 100, 300, 300, 200, 'A')",
    "p.node('b', 700, 300, 300, 200, 'B')",
    "p.edge('e', 'a', 'b', [(400, 400), (690, 400)])",
    `write([p], ${JSON.stringify(join(out, "bad.drawio"))})`,
  ].join("\n"));
  const r = py(script);
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /endpoint \(690, 400\) not on outline of b/);
  assert.equal(existsSync(join(out, "bad.drawio")), false);
});

test("labels that cover another line fail the lint", () => {
  const out = mkdtempSync(join(tmpdir(), "arch-lint-"));
  const script = join(out, "lint.py");
  writeFileSync(script, [
    "import sys",
    `sys.path.insert(0, ${JSON.stringify(join(SKILL, "scripts"))})`,
    "from drawio_kit import Page, write",
    "p = Page('c1', 'C1', 'Lint', 'test')",
    "p.node('a', 100, 300, 300, 200, 'A')",
    "p.node('b', 700, 300, 300, 200, 'B')",
    "p.edge('e1', 'a', 'b', [(400, 350), (700, 350)], 'First', (550, 330))",
    "p.edge('e2', 'a', 'b', [(400, 450), (700, 450)], 'Covers e1', (550, 355))",
    `write([p], ${JSON.stringify(join(out, "lint.drawio"))})`,
  ].join("\n"));
  const r = py(script);
  assert.equal(r.status, 1);
  assert.match(r.stdout, /c1: label e2 masks edge e1/);
});
