# Upstream: visionos

- Source: https://github.com/fusengine/agents
- Path: `plugins/swift-apple-expert/skills/visionos`
- Commit: `5b405795b3951350fe486f8f607af031d96bf36b`
- Author: Fusengine Sàrl
- License: MIT, full text in [`licenses/fusengine-claude-plugins.MIT.txt`](https://github.com/imaginaerumai/field-tested-skills/blob/main/licenses/fusengine-claude-plugins.MIT.txt)

This skill is original. Only these files are vendored from upstream:

- `references/spatial-computing.md`
- `references/realitykit.md`
- `references/realitykit-27.md`
- `references/arkit-spatial.md`
- `references/spatial-web.md`
- `references/ornaments.md`

Regenerate with `node scripts/port.mjs`. Never hand-edit the vendored files.

## Changes from upstream

- `references/spatial-computing.md`: replaced `| ImmersiveSpace | 3D unbounded | Full environment takeover |` with `` | ImmersiveSpace | 3D unbounded | Content around the person; `.mixed` by default, windows stay visible | ``. Reason: Apple: immersive spaces default to .mixed and the app's windows remain visible (developer.apple.com/documentation/swiftui/immersivespace).
- `references/spatial-computing.md`: replaced the 2-line block starting `- Takes over environment` with the 2-line block starting `` - Defaults to `.mixed`: content joins the person's surroundings; `.full` replaces them ``. Reason: same Apple source as above.
- `references/realitykit.md`: replaced `let entity = try await Entity(named: "model.usdz")` with `let entity = try await Entity(named: "model")`. Reason: Apple: the name parameter omits the filename extension (developer.apple.com/documentation/realitykit/entity/init(named:in:)).
- `references/ornaments.md`: replaced `Hit targets >= 60x60 pt (HIG /accessibility, visionOS)` with `Hit targets 60x60 pt by default, never below the 28x28 pt minimum (HIG accessibility, visionOS)`. Reason: HIG lists 60x60 pt as the default control size and 28x28 pt as the minimum.
- `references/spatial-computing.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 8 emojis.
- `references/realitykit.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 8 emojis.
- `references/realitykit-27.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 9 emojis.
- `references/arkit-spatial.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 5 emojis.
- `references/spatial-web.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 4 emojis.
- `references/ornaments.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 8 emojis.
- Relative links that leave the skill folder point to the pinned upstream commit on GitHub.
- Checked against Apple documentation on 2026-12-10: spatial-computing.md, realitykit.md, ornaments.md. Not yet checked: realitykit-27.md, arkit-spatial.md, spatial-web.md.
