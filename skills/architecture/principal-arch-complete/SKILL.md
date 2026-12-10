---
name: principal-arch-complete
description: Draw editable C4 architecture diagrams (context, containers, components, code, deployment) as diagrams.net files, with a geometry linter and SVG and PNG exports. Use when the user asks for an architecture, C4, HLD, system context, container, component, or deployment diagram, or mentions .drawio or diagrams.net.
license: MIT
compatibility: Python 3.9 or later for building and exporting. Node with an existing Playwright install for PNG rendering.
metadata:
  author: Marcin Jeziorek
  version: "1.0.0"
---

# Principal architecture, complete

Produce architecture diagrams a principal engineer would sign. Every box and arrow traces to evidence. The geometry is linted before anything is written, and the exported image is checked by eye.

`SKILL_DIR` below means the folder that contains this file.

## Steps

1. State what the drawing shows: the current implementation, a target release, or a deployment. Ground each in its evidence: code for implementation, agreed decisions for a target, deployment records for deployment. Done when the subtitle names the state and its date.
2. Pick the views. C1 system context, C2 containers (runtime apps and stores), C3 components inside one container, C4 code for one critical path, or a deployment view for hosting and networks. Put the most important view first. Done when each view answers one question you can write down.
3. List the elements and relationships with their source. Do not invent services, stores, or connections to make a view look complete. Mark unknowns in the footer. Done when every box and arrow has a source or a footer caveat.
4. Write a build script. Copy `SKILL_DIR/assets/examples/example_build.py`. It is the single edited source for the diagram, so never hand-edit the generated `.drawio`. Done when `python3 my_build.py OUT` prints `lint ok`.
5. Export and render:

   ```bash
   python3 SKILL_DIR/scripts/export_drawio.py OUT/architecture.drawio --output OUT/out
   node SKILL_DIR/scripts/render_png.mjs OUT/out --playwright /abs/path/to/node_modules/playwright --scale 2
   ```

   Find an existing Playwright with `find ~ -path "*node_modules/playwright/package.json" -maxdepth 7`. Do not install packages only to render.
6. Look at every PNG you changed. The lint is necessary but not sufficient. Check the list in [references/review.md](references/review.md). Done when each view passes it, or you state the defect you accept and why.
7. Deliver the `.drawio` path, the PNG paths, and one sentence on material assumptions or unverified points.

## What the linter rejects

`scripts/drawio_kit.py` refuses to write when it finds any of these:

- An arrow endpoint off the source or target outline.
- A diagonal segment.
- A line passing through another node.
- A label covering a node, another line, a boundary edge, or a boundary title.
- Two lines sharing a corridor.
- A node straddling a boundary, or sitting under its title strip.
- Text wider than its box.
- A footer line that would be cropped.

## Files

| File | Purpose |
|---|---|
| [scripts/drawio_kit.py](scripts/drawio_kit.py) | Builder and linter. `Page.boundary`, `node`, `edge`, `footer`, then `write()`. Python standard library only. |
| [scripts/export_drawio.py](scripts/export_drawio.py) | Exports each page to `<file>-<page>.svg` with no network. Rejects compressed XML, auto-routed edges, and edge labels. |
| [scripts/render_png.mjs](scripts/render_png.mjs) | Renders the SVGs to PNG with an existing Playwright. |
| [scripts/confluence_publish.py](scripts/confluence_publish.py) | Optional. Publishes PNGs and the `.drawio` to a Confluence Cloud page, idempotently. Run only when the user names the page. The spec format is in its docstring. |
| [assets/examples/example_build.py](assets/examples/example_build.py) | Worked example: a fictional grocery system in two views. Output: `pantry-c1.png`, `pantry-c2.png`. |
| [references/style.md](references/style.md) | Visual defaults and diagrams.net XML conventions. |
| [references/review.md](references/review.md) | Architecture and visual review checklist with known failure modes. |

## Icons

`assets/icons` holds four hand-drawn icons: `app`, `database`, `user`, `browser`. Cloud vendor icons are not bundled, because their terms allow use in diagrams but not redistribution inside a tool. To use Azure icons, download Microsoft's set from the [Azure icons page](https://learn.microsoft.com/en-us/azure/architecture/icons/), accept its terms, and copy the SVGs you need into `assets/icons` with short names. Use a vendor icon only for that vendor's matching service, and put the product name next to it.
