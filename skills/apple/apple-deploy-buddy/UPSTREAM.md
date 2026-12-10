# Upstream: apple-deploy-buddy

- Source: https://github.com/fusengine/agents
- Path: `plugins/swift-apple-expert/skills/build-distribution`
- Commit: `5b405795b3951350fe486f8f607af031d96bf36b`
- Author: Fusengine Sàrl
- License: MIT, full text in [`licenses/fusengine-claude-plugins.MIT.txt`](https://github.com/imaginaerumai/field-tested-skills/blob/main/licenses/fusengine-claude-plugins.MIT.txt)

Regenerate with `node scripts/port.mjs`. Never hand-edit the part of SKILL.md above `## Field notes`.

## Changes from upstream

- Description rewritten to state when to use the skill (Agent Skills spec recommends what + when).
- Replaced the 11-line block starting `## Agent Workflow (MANDATORY)` with the 7-line block starting `## Before any release`. Reason: agent-neutral: the upstream block names Fusengine-only agents and one MCP server.
- Forked and renamed from `build-distribution` to `apple-deploy-buddy`.
- `SKILL.md`: stopslop fix removed 1 dashes (ranges became "to", others a comma) and 0 emojis.
- Dropped non-spec frontmatter `versions:`. Agents that support it can add it back locally.
- Dropped non-spec frontmatter `user-invocable: false`. Agents that support it can add it back locally.
- Dropped non-spec frontmatter `references: references/code-signing.md, references/testflight.md, references/app-store.md, references/app-icons.md, references/storekit2.md, references/storekit-2026-updates.md, references/app-review-guidelines.md, references/age-ratings.md, references/privacy-manifest.md, references/eu-alternative-distribution.md, references/app-store-connect-2026.md`. Agents that support it can add it back locally.
- Dropped non-spec frontmatter `related-skills: swift-core, ios, macos, mcp-tools`. Agents that support it can add it back locally.
- `references/app-icons.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 6 emojis.
- `references/app-store.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 8 emojis.
- `references/code-signing.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 8 emojis.
- `references/testflight.md`: stopslop fix removed 0 dashes (ranges became "to", others a comma) and 8 emojis.
- Relative links that leave the skill folder point to the pinned upstream commit on GitHub.
- Added the Origin note and the Field notes section.
