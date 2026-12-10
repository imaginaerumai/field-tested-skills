---
name: visionos
description: Build and debug Apple Vision Pro apps with lessons that grow after every run. Use for RealityKit, ImmersiveSpace, hand tracking, ornaments, USDZ assets, the visionOS simulator, device logs, or a visionOS bug.
license: MIT
metadata:
  author: Marcin Jeziorek
  version: "1.0.0"
  inspired-by: "visionos skill by Fusengine (swift-apple-expert, MIT); reference files vendored"
  inspired-by-license: licenses/fusengine-claude-plugins.MIT.txt
---

# visionOS

> **Origin.** Written by Marcin Jeziorek from work on his own Vision Pro apps. The six files in `references/` other than `lessons.md` are vendored from Fusengine's [swift-apple-expert](https://github.com/fusengine/agents) visionos skill (MIT), with corrections listed in [UPSTREAM.md](UPSTREAM.md).

Vision Pro work learns from its own mistakes. Every run starts from the lessons already paid for and ends by adding the ones it paid for itself.

## Steps

1. Read the lessons. Read [references/lessons.md](references/lessons.md) in full before planning. Done when you can name every lesson that bears on the task, or say "none".
2. Check the API, then write. Look up every RealityKit, ARKit, and SwiftUI for visionOS API you call or state a fact about in Apple's documentation, including its visionOS availability against the project's `XROS_DEPLOYMENT_TARGET`. Context7 ids: `/websites/developer_apple_realitykit`, `/websites/developer_apple_arkit`, `/websites/developer_apple_swiftui`. Otherwise use developer.apple.com. Done when each call you add has a doc you read this session.
3. Prove it in the simulator. Run the `apple-preflight` skill first if it is installed. Build for `generic/platform=visionOS Simulator`, install, and launch with the state you need as launch arguments. Then look at a screenshot (see "Simulator loop" in `lessons.md`). Done when a screenshot shows the change working, or you state exactly what the simulator cannot show (hands, real pinch, device memory) and ask for a device test.
4. Harvest lessons, after every use of this skill. Review the run for anything that cost a retry. That includes a bug you caused, a wrong assumption, a tool quirk, a misread log line, a user correction, or a verified API fact. Add or update an entry in `lessons.md` in the format below. Merge near-duplicates and delete entries the run proved stale. Facts about one app go to that repo's `AGENTS.md`. Done when you have edited `lessons.md` or can say in one line why the run taught nothing new. Report which in your final message.

## Lesson format

```
### <symptom, as the user or the log shows it>
- Cause: <root cause, verified how>
- Fix: <what works, with the API or command>
- Seen: <yyyy-mm-dd, project>
```

Write the symptom as the next agent will meet it, such as a log line or a screenshot description, so a search for it lands here.

## Reference

| Need | File |
|---|---|
| Lessons, simulator loop, log triage, visionOS 26 and 27 changes | [lessons.md](references/lessons.md) |
| Windows, volumes, immersive spaces | [spatial-computing.md](references/spatial-computing.md) |
| RealityView, entities, 3D content | [realitykit.md](references/realitykit.md) |
| RealityKit 27 additions | [realitykit-27.md](references/realitykit-27.md) |
| ARKit providers: hands, world, accessories | [arkit-spatial.md](references/arkit-spatial.md) |
| Spatial web content | [spatial-web.md](references/spatial-web.md) |
| Attachments and ornaments | [ornaments.md](references/ornaments.md) |
