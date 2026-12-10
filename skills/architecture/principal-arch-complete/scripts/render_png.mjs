// Render SVG exports locally. --playwright resolves an existing Playwright module;
// otherwise use installed playwright or @playwright/test. No downloads/installations.
// --scale N sets deviceScaleFactor (default 1; use 2 for crisp Confluence/slide images).
import { readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
const [directory, ...rest] = process.argv.slice(2);
if (!directory) throw new Error('Usage: node render_png.mjs OUTPUT_DIR [--playwright /absolute/path/to/module]');
const require = createRequire(import.meta.url);
const flag = (name) => { const i = rest.indexOf(name); return i >= 0 ? rest[i + 1] : undefined; };
const supplied = flag('--playwright');
const scale = Number(flag('--scale') ?? 1);
let chromium;
if (supplied) ({ chromium } = require(supplied));
else {
  try { ({ chromium } = require('playwright')); }
  catch { ({ chromium } = require('@playwright/test')); }
}
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ deviceScaleFactor: scale });
  for (const file of (await readdir(directory)).filter(f => f.endsWith('.svg')).sort()) {
    const source = await readFile(path.join(directory, file), 'utf8');
    const dimensions = source.match(/<svg[^>]*width="(\d+)"[^>]*height="(\d+)"/);
    if (!dimensions) throw new Error(`Missing explicit SVG dimensions: ${file}`);
    await page.setViewportSize({ width: Number(dimensions[1]), height: Number(dimensions[2]) });
    await page.setContent(source);
    await page.addStyleTag({ content: 'body{margin:0}' });
    await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); });
    const output = path.join(directory, file.replace(/\.svg$/, '.png'));
    await page.screenshot({ path: output });
    process.stdout.write(`${output}\n`);
  }
} finally { await browser.close(); }
