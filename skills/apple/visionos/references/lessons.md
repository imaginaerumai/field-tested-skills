# visionOS lessons

Paid-for knowledge. Read it in full before planning, and add to it after every run (`SKILL.md`, step 4). API facts here were checked against Apple's documentation on 2026-12-10 unless the entry says otherwise.

## Simulator loop

The fastest check that a visionOS change works, with no clicking:

```sh
xcodebuild build -project App.xcodeproj -scheme App -destination 'generic/platform=visionOS Simulator' \
  -derivedDataPath "$TMPDIR/dd-vision" CODE_SIGNING_ALLOWED=NO 2>&1 | grep -E "error:|BUILD (SUCCEEDED|FAILED)"
ID=$(xcrun simctl list devices available | awk -F'[()]' '/Apple Vision Pro/{print $2; exit}')
xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b
xcrun simctl install "$ID" "$TMPDIR/dd-vision/Build/Products/Debug-xrsimulator/App.app"
xcrun simctl launch "$ID" <bundle-id> -someDefaultsKey YES     # `-key value` lands in UserDefaults
sleep 20; xcrun simctl io "$ID" screenshot "$TMPDIR/shot.png"  # then read the PNG
footprint -p "$(pgrep -f 'App.app/App' | head -1)"            # memory: phys_footprint and peak
```

- Drive state through launch arguments (the `UserDefaults` argument domain, or a `#if DEBUG` argument the app reads) instead of tapping the simulator.
- The simulator has no hand tracking. `HandTrackingProvider.isSupported` is false there, because the simulator supports no ARKit data providers. Its camera is fixed, so it cannot show side or rear content, pinches, or device memory limits. Say so and ask for a device run.
- `xcodebuild test` needs an existing device. Use `-destination 'id=<udid>'` from `simctl list`, never a guessed name.

### "Unable to find application named 'Simulator'" on Xcode 27
- Cause: Xcode 27 replaced Simulator.app with Device Hub ([Xcode 27 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes)). AppleScript and `open -a Simulator` no longer find it.
- Fix: drive simulators with `xcrun simctl`. When a person must see the device, run `open -a DeviceHub`. The `apple-preflight` skill checks this.
- Seen: 6 times in 3 logged sessions, 2026.

## Log triage

Device logs from a WKWebView app carry system noise. These lines appeared with a healthy app and are not the bug on their own:
`non-launching port is incompatible with service identifier "com.apple.PointerUI..."`, `sandbox_extension_issue_file failed`, `XPC connection to containermanagerd invalidated`, `Failed to acquire RBS assertion 'WebKit Media Playback'`, `nw_socket_copy_info ... TCP_INFO failed`, `Trying to convert coordinates between views that are in different UIWindows`, `TBB Global TLS count`.

Look for the app's own `Logger` lines instead, and give every load path a `Logger.error` so failures show by name. `Debug session ended with code 9: killed` is SIGKILL. Stopping from Xcode looks the same as a memory kill, so measure with `footprint` before blaming memory.

## visionOS 26 and 27 changes that break builds or behavior

Source: Apple's visionOS 26 and 27 release notes and API pages.

### The app fails to launch after moving to the visionOS 27 SDK
- Cause: apps built with the latest SDK must adopt the scene-based life cycle.
- Fix: move UIKit app setup to a `UISceneDelegate`, or use the SwiftUI `App` life cycle.

### `@State` code that compiled on 26 fails on 27
- Cause: in the 27 SDK `@State` is a macro, and its initial value expression is no longer re-evaluated. An initial value plus assignment in `init`, or `@State` combined with other property wrappers, no longer compiles.
- Fix: give the state one initial value, or set it in `.onAppear` or `.task`.

### "'AVAudioSessionInterruptionNotification' is deprecated: first deprecated in visionOS 27.0"
- Cause: on visionOS 27 the interruption notification, `InterruptionType`, and `InterruptionOptions` are deprecated.
- Fix: observe `AVAudioSession.didBecomeInactiveNotification` and `AVAudioSession.resumptionRecommendationNotification`, both new in 27.0. Seen 21 times across 5 logged sessions.

### Hand joints report `isTracked == false` more often since visionOS 26
- Cause: 26 changed `isTracked` sensitivity. It can return false in poor light or when the hand is occluded.
- Fix: keep the last good pose for a few frames instead of dropping input at once.

### Observable models in an immersive space are gone after the space closes
- Cause: since visionOS 26, ImmersiveSpace content is evaluated lazily, and observable models created inside it are de-initialized when it closes.
- Fix: keep state that must survive in an app-lifetime store, as in the CancellationError lesson below.

## Immersive spaces and RealityView

### With an immersive backdrop on, the window's ornaments (menu) and move bar vanish, and the menu "can't be closed"
- Cause: a skybox sphere in a `.mixed` ImmersiveSpace hid the window's ornaments and its move bar, while the window itself still showed. Confirmed by simulator screenshots with and without the sphere.
- Fix: switch the space to `.full` while the backdrop is on, with `.immersionStyle(selection: $style, in: .mixed, .full)` and `style = .full` set from a view's `.onChange`. In `.full` the ornaments and the move bar show over the scene, and the system still shows the hands. Also close any app menu when its buttons open or close a space, so app state tied to the menu cannot stay stuck behind a hidden ornament.
- Seen: 2026-12-09, Monke.

### "... did not load: CancellationError" for every asset, and the immersive content never appears
- Cause: loading ran in a `.task(id:)` on the ImmersiveSpace's view. SwiftUI cancelled it mid-load when it rebuilt the space's view. Every later `await` threw at once, and a `loaded = true` flag set before the awaits blocked any retry.
- Fix: build heavy immersive content once in an app-lifetime unstructured `Task` held by a `@MainActor` store. The view awaits `task.value` and only parents the entity. Set "loaded" only after success. Load lazily, the first time the feature is on.
- Seen: 2026-12-09, Monke.

### Content inside the space has to clear the window
- Cause: the window opens straight ahead of the space origin (`-z`). Scattered props landed between the eyes and the window.
- Fix: keep a wedge in front of `-z` free, measured with each prop's `visualBounds` radius. Crowns spread wider than the stem position. Allow only props lower than the window's bottom edge there.
- Seen: 2026-12-09, Monke.

### A 360 degree backdrop (skybox)
- Fix (visionOS 2 and later): build the sphere yourself with `MeshDescriptor` (positions, `textureCoordinates`, `.triangles`) instead of `MeshResource.generateSphere`. With `generateSphere` the panorama came out rotated about 100 degrees. Apple documents no UV layout for it.
- With `MeshDescriptor`, texture v = 0 is the image's bottom row, so `v = 1 - theta/pi` renders upright (observed, not documented).
- Use `UnlitMaterial(texture:)` with `faceCulling = .none` (both visionOS 2.0 and later), and center the sphere at eye height (`y` near 1.4).
- Light the rest from the same image: `EnvironmentResource(equirectangular:withName:)` into an `ImageBasedLightComponent` on one entity, and `ImageBasedLightReceiverComponent(imageBasedLight:)` on each lit entity.
- Floor: a disc mesh whose vertex UVs are the panorama coordinates of the direction from the eye to that vertex, with the same texture. The painted ground then runs to the feet with no seam, and 3D props have something to stand on. A flat or photo floor clashed with the backdrop.
- Source art: the owner wanted the app's own style. AI images came out near 1408x704 and looked pixelated at 360 degrees. A photo HDRI was sharp but had camera colors. Rendering the app's own 3D world offline with a cube camera to an 8192x4096 equirect gave the right look. Stylized art compresses to about 3 MB as HEIC (`sips -s format heic`). Render once and ship the image.
- Seen: 2026-12-09, Monke.

### Per-frame motion
- Fix: a `Component` plus `System` with an `EntityQuery` and `context.entities(matching:updatingSystemWhen: .rendering)`, registered once. Share ARKit hand positions with it through a `@MainActor` static that the hand-tracking loop writes.
- Seen: 2026-12-09, Monke.

## Hands and input

### The character jumps when the player picks something in a menu (Immersive)
- Cause: ARKit finger tracking reads thumb-to-finger contact wherever the eyes are, so the pinch that presses an ornament button is also a game input.
- Fix: gate all hand input while any native menu is open, and release held keys on open. After it closes, wait until the hands are seen at rest before forwarding again. The pinch that opens the menu can still register once.
- Seen: 2026-12-09, Monke.

### Hand tracking returns no data
- Cause: ARKit data reaches an app only while it presents a Full Space and other apps are hidden.
- Fix: plan finger controls around opening an immersive space. Add `NSHandsTrackingUsageDescription` to Info.plist.

### A Bluetooth mouse moves the system pointer, but relative mouse input never reaches the app
- Known: `GCMouse` and `UIViewController.prefersPointerLocked` are both available on visionOS 1.0 and later. In a game-streaming client, `GCMouse` movement deltas did arrive (device logs, 2026-10-19).
- Unknown: Apple documents no visionOS-specific behavior for pointer lock. It says only that the system may not honor the request. Treat "pointer lock works" as unverified until a device log shows it.

## USDZ and 3D assets

### Poly Haven models (CC0) into RealityKit
- They come as `.usdc` plus textures (`files/<id>`, then `usd`, then `2k`). Four traps, all hit:
  - Z-up: rotate minus pi/2 about X after loading.
  - Several variants sit 1 to 4 m apart in one file (`<name>_a`, `_b`, with bark and leaves as pairs at one spot). Split children by position and recenter each, or every clone drags all variants along.
  - The material has a MaterialX output (`outputs:mtlx:surface`) beside `UsdPreviewSurface`. Drop the MaterialX connection and add `float inputs:opacityThreshold = 0.5` for alpha-cut leaves.
  - EXR maps: `sips` cannot read EXR. Fetch the same map as JPG from the API (`nor_gl`, `Rough`, `Diffuse`, then `2k`, then `jpg`).
- Package: `usdcat model.usdc -o model.usda`, edit, `usdcat model.usda -o plant.usdc`, then `usdzip out.usdz plant.usdc textures/...`. A text `.usda` inside the USDZ was 3 times bigger. `usdcat` and `usdzip` ship in `/usr/bin`. `usdzconvert` and Python `pxr` were not installed.
- Load with `try await Entity(contentsOf: Bundle.main.url(forResource:withExtension:subdirectory:))` from a folder reference. `Entity(named:)` takes the name without its extension.
- Seen: 2026-12-09, Monke.

### visionOS-only assets bloat the iPhone and Mac apps
- Fix: asset catalog images with `"idiom" : "vision"`. Exclude folder references per SDK with `EXCLUDED_SOURCE_FILE_NAMES[sdk=iphoneos*]`, `[sdk=iphonesimulator*]`, and `[sdk=macosx*]`. Verify by listing the built `.app` and running `du -sh Assets.car`.
- Seen: 2026-12-09, Monke.

## Project files

### A repo with `project.yml` (XcodeGen) and a hand-edited `project.pbxproj`
- Running `xcodegen` rewrites the pbxproj and drops uncommitted Xcode edits. With local pbxproj changes, add files by hand in all four places (PBXBuildFile, PBXFileReference, group children, build phase) and mirror the change in `project.yml`.
- Seen: 2026-12-09, Monke.

### Game controller support silently gone after moving Info.plist keys into build settings
- Cause: Xcode moved Info.plist keys to `INFOPLIST_KEY_*` build settings. `GCSupportedGameControllers` is an array of profiles and has no such setting in our tests, so it was dropped. Allowed profiles: `DirectionalGamepad`, `SpatialGamepad` (PS VR2 Sense), `ExtendedGamepad`, `MicroGamepad`.
- Fix: keep array-valued keys in `Info.plist`. After any Info.plist change, check the built product with `plutil -p <App>.app/Info.plist | grep GCSupported`.
- Seen: 2026-12-09, Monke.

### Small API traps
- `PhysicallyBasedMaterial.metallic` and `.roughness` take `.init(floatLiteral:)`, not a bare `Int`.
- `UnlitMaterial(texture:)` and `faceCulling` are visionOS 2.0 and later.
