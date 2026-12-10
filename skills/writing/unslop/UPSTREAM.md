# Upstream: unslop

- Source: https://github.com/cursor/plugins
- Path: `pstack/skills/unslop`
- Commit: `86f7cdeff476dad1196e2edc7137488e68b97788`
- Author: Lauren Tan (poteto)
- License: MIT, full text in [`licenses/pstack.MIT.txt`](https://github.com/imaginaerumai/field-tested-skills/blob/main/licenses/pstack.MIT.txt)

Regenerate with `node scripts/port.mjs`. Never hand-edit the part of SKILL.md above `## Field notes`.

## Changes from upstream

- Description rewritten to state when to use the skill (Agent Skills spec recommends what + when).
- Dropped non-spec frontmatter `disable-model-invocation: true`. Agents that support it can add it back locally.
- Relative links that leave the skill folder point to the pinned upstream commit on GitHub.
- Added the Origin note and the Field notes section.
