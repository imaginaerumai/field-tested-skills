# Field data

How the field notes in this repo were found.

## Source

My own local coding-agent history: 735 sessions with recorded tool calls, from 2026-02-27 to 2026-12-10. OpenCode stores them in a SQLite file (`~/.local/share/opencode/opencode.db`). Older sessions live in the `part` table (651 sessions) and newer ones in `session_part` (84 sessions). Raw logs never leave my machine. This repo publishes only counts and short quotes with names, companies, URLs, and data removed.

## Method

1. Usage. Count skill loads per skill and per session from tool calls named `skill`. This picked which skills made the cut.
2. Friction. For each skill, read the user messages that follow a load and look for corrections ("no", "again", "you didn't", "still"), repeated requests, and complaints.
3. Tool errors. For CLI-backed skills, group tool outputs by error text and count sessions. Example: `Unknown ref` appeared 19 times in 12 `agent-browser` sessions.
4. Ratios. Compare paired actions. Example: 1,356 `agent-browser open` calls against 320 `close` calls.
5. Exclusions. Counts leave out the session that wrote the note and its subagents, so a phrase discussed while writing it is not counted as evidence.

Counts come from SQL `LIKE` matching, so treat them as approximate. A field note cites its count and labels anything inferred.

## Usage that set the lineup

| Skill (as installed then) | Loads | Sessions |
|---|---|---|
| agent-browser | 168 | 144 |
| humanizer (replaced by `stopslop`) | 42 | 38 |
| grill-me | 34 | 27 |
| diagnose (now `diagnosing-bugs`) | 13 | 7 |
| build-distribution (forked as `apple-deploy-buddy`) | 10 | 4 |
| write-a-skill (now `writing-for-agents`) | 9 | 9 |
| visionos | 5 | 2 |

`retro`, `unslop`, `handoff`, and `purge-stress` are in because `principal-autopilot` depends on them, not because of load counts. `principal-arch-complete` is in on request. Its source skill has no recorded loads. Domain skills tied to one employer's systems were left out.

## Apple app sessions

16 sessions did real Apple app work across iOS, iPadOS, macOS, and visionOS. Recurring problems, which set `apple-preflight`, `apple-deploy-buddy`, and the `visionos` lessons:

| Problem | Hits | Sessions |
|---|---|---|
| visionOS 26 and 27 deprecation warnings | 21 | 5 |
| Swift 6 concurrency errors (Sendable, actor isolation) | 22 | 5 |
| `NODE_TLS_REJECT_UNAUTHORIZED` warning from a Node build tool | 87 | 4 |
| `Unable to find application named 'Simulator'` (Xcode 27 replaced it with Device Hub) | 6 | 3 |
| Wrong active developer directory (Command Line Tools) | 3 | 2 |
| User blocked by signing, pairing, or provisioning | about 6 | several |
| App Store screenshots rejected for dimensions | 2 | 1 |

## Rule for new field notes

A field note states what it changes and the evidence behind it: a failure seen in real use, a cross-agent portability gap, or a measured number. No evidence, no note.
