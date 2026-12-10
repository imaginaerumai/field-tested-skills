#!/usr/bin/env node
// Regenerates derived content from pinned upstream commits (upstream.json).
//
// Two kinds of entries:
//   derived skill  The whole skill comes from upstream. SKILL.md above "## Field notes" is generated;
//                  everything from that heading down is ours and is preserved. `fork` renames it.
//   vendor         The skill is ours. Only the listed upstream files are copied into it.
//
// Every generated text file gets, in order: the recorded `edits`, the dash fix (if `dashes`),
// and absolute GitHub links for relative links that leave the skill folder.
// `stopslop: true` applies the mechanical part of the stopslop standard: no dashes, no emojis.
//
//   node scripts/port.mjs            write
//   node scripts/port.mjs --check    exit 1 if any generated file drifted from upstream
//   PORT_CACHE=/tmp/x node scripts/port.mjs   reuse clones
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, posix, relative, resolve } from "node:path";

const ROOT = resolve(dirname(new URL(import.meta.url).pathname), "..");
const CHECK = process.argv.includes("--check");
const CACHE = process.env.PORT_CACHE ?? join(tmpdir(), "field-tested-skills-port");
const manifest = JSON.parse(readFileSync(join(ROOT, "upstream.json"), "utf8"));
const FIELD_NOTES = "\n## Field notes\n";
// Absolute, so links still work after a skill folder is copied out of this repo.
const REPO_URL = "https://github.com/imaginaerumai/field-tested-skills/blob/main/";
const SPEC_KEEP = new Set(["name", "description", "license", "compatibility", "allowed-tools"]);
const TEXT = /\.(md|txt|ya?ml|json|py|mjs|js|sh|swift)$/;

const git = (cwd, ...args) => execFileSync("git", args, { cwd, stdio: ["ignore", "pipe", "pipe"] }).toString();

function checkout(source, paths) {
  const dir = join(CACHE, source.repo.replace("/", "__"));
  if (!existsSync(join(dir, ".git"))) {
    mkdirSync(dir, { recursive: true });
    git(dir, "init", "-q");
    git(dir, "remote", "add", "origin", `https://github.com/${source.repo}.git`);
  }
  git(dir, "sparse-checkout", "set", "--no-cone", ...paths.map((p) => (p === "." ? "/*" : `/${p}/`)));
  git(dir, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", source.commit);
  git(dir, "checkout", "-q", "FETCH_HEAD");
  return dir;
}

function splitFrontmatter(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!m) throw new Error("upstream SKILL.md has no frontmatter");
  const fields = [];
  for (const line of m[1].split("\n")) {
    if (/^\S/.test(line)) fields.push({ key: line.split(":")[0], lines: [line] });
    else fields.at(-1).lines.push(line);
  }
  return { fields, body: text.slice(m[0].length) };
}

const inline = (s) => (s.includes("`") ? `\`\` ${s} \`\`` : `\`${s}\``);
// Multi-line edits render as a summary; the full text lives in upstream.json.
const code = (s) => (s.includes("\n") ? `the ${s.split("\n").length}-line block starting ${inline(s.split("\n")[0])}` : inline(s));
const yamlStr = (s) => (/[:#'"\n]|^\s|\s$/.test(s) ? JSON.stringify(s) : s);
const heading = (name) => name.charAt(0).toUpperCase() + name.slice(1).replace(/-/g, " ");

// Mechanical stopslop fix outside code. Dash ranges become "to", every other dash a comma.
// Emojis are removed with their trailing space; upstream bullets already say "Don't" in words.
export function fixSlop(text) {
  let dashes = 0, emojis = 0;
  const fix = (s) => s
    .replace(/(\d)\s*[\u2013\u2014]\s*(\d)/g, (_, a, b) => (dashes++, `${a} to ${b}`))
    .replace(/\s*[\u2014\u2013]\s*/g, () => (dashes++, ", "))
    .replace(/ -- /g, () => (dashes++, ", "))
    .replace(/\p{Extended_Pictographic}\uFE0F? ?/gu, () => (emojis++, ""));
  const out = text.split(/(```[\s\S]*?```|`[^`\n]*`)/g).map((part, i) => (i % 2 ? part : fix(part))).join("");
  return { text: out, dashes, emojis };
}

function rewriteEscapingLinks(text, file, skillPath, source) {
  return text.replace(/\]\((?!https?:|#|mailto:)([^)\s#]+)(#[^)]*)?\)/g, (m, link, hash = "") => {
    const resolved = posix.normalize(posix.join(posix.dirname(posix.join(skillPath, file)), link));
    if (resolved === skillPath || resolved.startsWith(`${skillPath}/`)) return m;
    return `](https://github.com/${source.repo}/blob/${source.commit}/${resolved}${hash})`;
  });
}

function transform(entry, source, file, text, log) {
  for (const e of entry.edits.filter((e) => (e.file ?? "SKILL.md") === file)) {
    const n = text.split(e.find).length - 1;
    if (n !== 1) throw new Error(`${entry.name}/${file}: edit must match exactly once, matched ${n}: ${e.find}`);
    text = text.replace(e.find, e.replace);
  }
  if (entry.stopslop && file.endsWith(".md")) {
    const r = fixSlop(text);
    text = r.text;
    if (r.dashes || r.emojis) log.push(`- \`${file}\`: stopslop fix removed ${r.dashes} dashes (ranges became "to", others a comma) and ${r.emojis} emojis.`);
  }
  return file.endsWith(".md") ? rewriteEscapingLinks(text, file, entry.path, source) : text;
}

function listFiles(dir, base = "") {
  return readdirSync(join(dir, base)).flatMap((e) => {
    const rel = base ? `${base}/${e}` : e;
    if (e === ".DS_Store" || e === "__pycache__") return [];
    return statSync(join(dir, rel)).isDirectory() ? listFiles(dir, rel) : [rel];
  });
}

function buildSkillMd(entry, source, text, log) {
  const { fields, body } = splitFrontmatter(text);
  const upstreamName = fields.find((f) => f.key === "name")?.lines[0].split(":")[1].trim();
  const dropped = fields.filter((f) => !SPEC_KEEP.has(f.key) && f.key !== "metadata").map((f) => f.lines.join("\n"));
  const upstreamVersion = fields.find((f) => f.key === "metadata")?.lines.join("\n").match(/version:\s*"?([^"\n]+)"?/)?.[1];

  const fm = ["---"];
  for (const f of fields.filter((f) => SPEC_KEEP.has(f.key))) {
    if (f.key === "name") fm.push(`name: ${entry.name}`);
    else if (f.key === "description" && entry.description) fm.push(`description: ${yamlStr(entry.description)}`);
    else if (f.key === "license") fm.push(`license: ${source.license}`);
    else fm.push(...f.lines);
  }
  if (!fields.some((f) => f.key === "license")) fm.splice(3, 0, `license: ${source.license}`);
  const tree = `https://github.com/${source.repo}/tree/${source.commit}/${entry.path === "." ? "" : entry.path}`.replace(/\/$/, "/");
  fm.push("metadata:", `  author: ${yamlStr(source.author)}`, "  adapted-by: Marcin Jeziorek",
    `  upstream: ${tree}`, `  upstream-license: ${source.licenseFile}`);
  if (upstreamVersion) fm.push(`  upstream-version: "${upstreamVersion}"`);
  fm.push("---", "", "");

  const forked = upstreamName && upstreamName !== entry.name;
  if (forked) log.unshift(`- Forked and renamed from \`${upstreamName}\` to \`${entry.name}\`.`);
  dropped.forEach((d) => log.push(`- Dropped non-spec frontmatter ${code(d.split("\n")[0])}. Agents that support it can add it back locally.`));
  const origin = [
    `> **Origin.** ${forked ? `Fork of \`${upstreamName}\`, written` : "Written"} by ${source.author} in [${source.repo}](https://github.com/${source.repo}) (${source.license}), pinned at \`${source.commit.slice(0, 7)}\`.`,
    "> The upstream text below is verbatim except the edits listed in [UPSTREAM.md](UPSTREAM.md). Our additions live under Field notes at the end.",
  ].join("\n");
  const trimmed = body.replace(/^\n+/, "");
  const h1 = trimmed.match(/^# .+\n/);
  const upstreamHalf = h1
    ? `${h1[0]}\n${origin}\n\n${trimmed.slice(h1[0].length).replace(/^\n+/, "")}`
    : `# ${heading(entry.name)}\n\n${origin}\n\n${trimmed}`;
  return `${fm.join("\n")}${upstreamHalf.replace(/\n+$/, "\n")}`;
}

function upstreamMd(entry, source, log, files) {
  return [
    `# Upstream: ${entry.name}`, "",
    `- Source: https://github.com/${source.repo}`,
    `- Path: \`${entry.path}\``,
    `- Commit: \`${source.commit}\``,
    `- Author: ${source.author}`,
    `- License: ${source.license}, full text in [\`${source.licenseFile}\`](${REPO_URL}${source.licenseFile})`,
    ...(entry.vendor ? ["", "This skill is original. Only these files are vendored from upstream:", "", ...files.map((f) => `- \`${f}\``)] : []),
    "", `Regenerate with \`node scripts/port.mjs\`. Never hand-edit ${entry.vendor ? "the vendored files" : "the part of SKILL.md above `## Field notes`"}.`, "",
    "## Changes from upstream", "",
    ...(entry.description ? ["- Description rewritten to state when to use the skill (Agent Skills spec recommends what + when)."] : []),
    ...entry.edits.map((e) => `- ${e.file ? `\`${e.file}\`: r` : "R"}eplaced ${code(e.find)} with ${code(e.replace)}. Reason: ${e.reason}.`),
    ...log,
    "- Relative links that leave the skill folder point to the pinned upstream commit on GitHub.",
    ...(entry.notes ?? []).map((n) => `- ${n}`),
    ...(entry.vendor ? [] : ["- Added the Origin note and the Field notes section."]),
    "",
  ].join("\n");
}

function generate(entry, upstreamDir) {
  const source = manifest.sources[entry.source];
  const srcDir = join(upstreamDir, entry.path);
  const out = join(ROOT, "skills", entry.category, entry.name);
  const files = (entry.include ?? listFiles(srcDir)).filter((f) => !(entry.vendor && f === "SKILL.md"));
  const log = [];
  const result = new Map();
  for (const f of files) {
    const raw = readFileSync(join(srcDir, f));
    if (!TEXT.test(f)) { result.set(f, raw); continue; }
    let text = transform(entry, source, f, raw.toString("utf8"), log);
    if (f === "SKILL.md") {
      const existing = existsSync(join(out, f)) ? readFileSync(join(out, f), "utf8") : "";
      const at = existing.indexOf(FIELD_NOTES);
      text = buildSkillMd(entry, source, text, log) + (at >= 0 ? existing.slice(at) : `${FIELD_NOTES}\nNone yet.\n`);
    }
    result.set(f, text);
  }
  result.set("UPSTREAM.md", upstreamMd(entry, source, log, files));
  return { out, result };
}

let drift = 0;
const bySource = Object.groupBy(manifest.skills, (s) => s.source);
for (const [sourceKey, entries] of Object.entries(bySource)) {
  const upstreamDir = checkout(manifest.sources[sourceKey], entries.map((s) => s.path));
  for (const entry of entries) {
    entry.edits ??= [];
    const { out, result } = generate(entry, upstreamDir);
    for (const [file, content] of result) {
      const target = join(out, file);
      const existing = existsSync(target) ? readFileSync(target) : null;
      const same = existing && Buffer.compare(existing, Buffer.from(content)) === 0;
      if (CHECK) { if (!same) { drift++; console.error(`✗ drift: ${relative(ROOT, target)}`); } continue; }
      mkdirSync(dirname(target), { recursive: true });
      writeFileSync(target, content);
    }
    if (!CHECK) console.log(`✓ ${relative(ROOT, out)} (${result.size} files)`);
  }
}
if (drift) process.exit(1);
