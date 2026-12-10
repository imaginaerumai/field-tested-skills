---
name: apple-preflight
description: Check the Xcode toolchain before building an Apple app, so failures name their fix. Use before any xcodebuild, simctl, or devicectl work for iOS, iPadOS, macOS, watchOS, tvOS, or visionOS, and when a build fails for a reason outside the code.
license: MIT
compatibility: macOS with Xcode and bash 3.2 or later.
metadata:
  author: Marcin Jeziorek
  version: "1.0.0"
---

# apple-preflight

Run one script before the first build of a session. It checks what broke Apple builds in real agent sessions and prints the exact fix for each problem.

## Steps

1. Run `scripts/apple-preflight --platform <ios|visionos|watchos|tvos|macos>`.
2. Fix every `FAIL` before building. Each one prints a `fix:` command. Commands that need `sudo` go to the user. Do not run them yourself.
3. Apply each `WARN` to the build you are about to run. For example, use the printed `-destination 'id=<udid>'` instead of a simulator name.
   Done when the script ends with `apple-preflight: ready for <platform>` and exits 0.

## What it checks, and why

Each check comes from repeated failures in 16 logged Apple app sessions (method in [docs/field-data.md](https://github.com/imaginaerumai/field-tested-skills/blob/main/docs/field-data.md)).

| Check | Failure it prevents | Seen |
|---|---|---|
| `xcode` | `xcodebuild requires Xcode, but active developer directory ... is a command line tools instance` | 3 times, 2 sessions |
| `builds` | `build.db: database is locked` when two builds share one DerivedData folder | 1 session |
| `simulator` | Builds aimed at a simulator name that does not exist. The script prints a UDID instead. | Agents switched to UDIDs after failures |
| `simulator-ui` | `Unable to find application named 'Simulator'`. Xcode 27 replaced Simulator.app with Device Hub ([Xcode 27 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes)), so AppleScript against "Simulator" fails. | 6 times, 3 sessions |
| `signing` | Device builds and archives with no code signing identity | About 6 user reports |
| `env` | `NODE_TLS_REJECT_UNAUTHORIZED=0` adds a warning to every Node-based tool call and disables TLS checks | 87 times, 4 sessions |

The script reads state and changes nothing. Exit code 0 means no `FAIL`, 1 means at least one, and 2 means bad usage.

## After the preflight

- Simulator builds need no signing. Add `CODE_SIGNING_ALLOWED=NO`.
- Drive simulators with `xcrun simctl`, not the GUI. Open Device Hub only when a person needs to see the device: `open -a DeviceHub`.
- For release work, use the `apple-deploy-buddy` skill.
