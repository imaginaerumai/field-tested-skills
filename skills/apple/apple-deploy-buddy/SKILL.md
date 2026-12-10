---
name: apple-deploy-buddy
description: "Ship Apple apps: code signing, provisioning, archive and upload, TestFlight, App Store submission, screenshots, app icons, and StoreKit, for iOS, iPadOS, macOS, and visionOS. Use when preparing a release, fixing signing errors, or uploading a build."
license: MIT
metadata:
  author: Fusengine Sàrl
  adapted-by: Marcin Jeziorek
  upstream: https://github.com/fusengine/agents/tree/5b405795b3951350fe486f8f607af031d96bf36b/plugins/swift-apple-expert/skills/build-distribution
  upstream-license: licenses/fusengine-claude-plugins.MIT.txt
---

# Apple deploy buddy

> **Origin.** Fork of `build-distribution`, written by Fusengine Sàrl in [fusengine/agents](https://github.com/fusengine/agents) (MIT), pinned at `5b40579`.
> The upstream text below is verbatim except the edits listed in [UPSTREAM.md](UPSTREAM.md). Our additions live under Field notes at the end.

<objective>
Covers app build, code signing, and distribution across all Apple platforms: certificate/profile management, TestFlight beta distribution, App Store submission, app icon/asset preparation, and StoreKit 2 in-app purchases/subscriptions.

Includes a release checklist (version/build number, layered Icon Composer app icon checked in default/dark/clear/tinted appearances, privacy manifest, release configuration, archive validation, TestFlight testing, screenshots, App Store metadata) and guidance on automating releases with fastlane and CI/CD (e.g. GitHub Actions).

Best practices favor automatic signing, TestFlight testing before any public release, incrementing the build number on every upload, and a mandatory privacy manifest for App Store submission.
</objective>

# Build & Distribution

App build, signing, and distribution for all Apple platforms.

## Before any release

1. Read the project's build settings: `xcodebuild -showBuildSettings -scheme <scheme>`.
2. Check current App Store requirements against Apple's docs before trusting any number here.
3. Run the `apple-preflight` skill if it is installed.

---

## Overview

### When to Use

- Preparing app for release
- Configuring code signing
- Uploading to TestFlight
- Submitting to App Store
- Creating app icons
- CI/CD pipeline setup

### Why Build Distribution Skill

| Feature | Benefit |
|---------|---------|
| Automatic signing | Simplifies certificate management |
| TestFlight | Beta testing with users |
| App Store | Public distribution |
| CI/CD | Automated releases |

---

## Reference Guide

| Need | Reference |
|------|-----------|
| Certificates, profiles | [code-signing.md](references/code-signing.md) |
| Beta testing | [testflight.md](references/testflight.md) |
| App Store submission | [app-store.md](references/app-store.md) |
| Icons, assets | [app-icons.md](references/app-icons.md) |
| In-app purchases, subscriptions | [storekit2.md](references/storekit2.md) |
| IAP/subscription changes 2025-2026 (offer codes, retention, multiseat, Bundles) | [storekit-2026-updates.md](references/storekit-2026-updates.md) |
| Review guidelines revisions, rejections | [app-review-guidelines.md](references/app-review-guidelines.md) |
| Age ratings, new declarations, regional age laws | [age-ratings.md](references/age-ratings.md) |
| Privacy manifest, required-reason API, SDK rule | [privacy-manifest.md](references/privacy-manifest.md) |
| EU DMA terms, trader status, Japan/Brazil | [eu-alternative-distribution.md](references/eu-alternative-distribution.md) |
| Nutrition Labels, Xcode Cloud, webhooks, product page assets | [app-store-connect-2026.md](references/app-store-connect-2026.md) |
| macOS Developer ID, notarization (macos skill) | `macos` skill `references/notarization.md` |

---

## Deadlines (read 2026-11-13, sources in each reference)

| Date | Action |
|------|--------|
| 2027-01-12 | Complete the Shared Location and Dating and Relationships age rating declarations ([age-ratings.md](references/age-ratings.md)) |
| 2027-02-01 | Developer ID certificates from the old Sub-CA stop working, `.pkg` signed with them stop installing: move to G2 ([code-signing.md](references/code-signing.md)) |
| Early 2027 | Regulated medical device status (EEA/UK/US) or updates are blocked; no new On-Demand Resources uploads ([app-store-connect-2026.md](references/app-store-connect-2026.md)) |
| April 2027 | Upload with the iOS/iPadOS/tvOS/visionOS/watchOS 27 SDK, iOS 15+ target; iPhone Duo screenshots (specs page: apps on the iOS 27.1 SDK or later; news: all submissions) ([app-store.md](references/app-store.md)). Today the minimum is the 26 SDK and iOS 13 |

---

## Release Checklist

- [ ] Version and build number updated
- [ ] Layered app icon (Icon Composer) checked in default/dark/clear/tinted appearances, incl. alternate icons ([HIG app icons](https://developer.apple.com/design/human-interface-guidelines/app-icons))
- [ ] Privacy manifest (PrivacyInfo.xcprivacy) valid, SDK manifests covered ([privacy-manifest.md](references/privacy-manifest.md))
- [ ] Release configuration
- [ ] Archive validates
- [ ] TestFlight tested
- [ ] Screenshots updated (no alpha, required sizes)
- [ ] Age rating, trader, medical device declarations ([age-ratings.md](references/age-ratings.md))
- [ ] App Store metadata complete

---

## Best Practices

1. **Automatic signing** - Let Xcode manage
2. **TestFlight first** - Always beta test
3. **Increment build** - Every upload needs new build number
4. **Privacy manifest** - Required for App Store
5. **fastlane** - Automate repetitive tasks
6. **CI/CD** - GitHub Actions for automation

## Field notes

Evidence: 16 logged Apple app sessions (method in [docs/field-data.md](https://github.com/imaginaerumai/field-tested-skills/blob/main/docs/field-data.md)). Apple facts were checked against Apple's pages on 2026-12-10. Each note links its source.

1. Check screenshot sizes before upload. App Store Connect rejected screenshots twice with "File dimensions are invalid". Accepted sizes ([screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications)):

   | Device | Pixels (portrait, landscape swaps them) |
   |---|---|
   | iPhone, Dynamic Island, large | 1320x2868, 1290x2796, or 1260x2736 |
   | iPhone, Dynamic Island, medium | 1206x2622 or 1179x2556 |
   | iPhone, Face ID, large | 1284x2778 or 1242x2688 |
   | iPad 13 inch | 2064x2752 or 2048x2732 |
   | Mac (16:10) | 2880x1800, 2560x1600, 1440x900, or 1280x800 |
   | Apple Vision Pro | 3840x2160 |

   Use PNG or JPEG with no alpha channel, at most 10 per device size. Check a file with `sips -g pixelWidth -g pixelHeight -g hasAlpha shot.png`. The page lists the medium iPhone class as required, but one table row still marks the 6.5 inch class as required when large-display shots are missing. Upload both iPhone classes to be safe.
2. Upload from the command line. The Distribute App button failed once and an `xcodebuild archive` failed with "No Accounts". The scripted path (flags from `xcodebuild -help`, Xcode 27.2):

   ```bash
   xcodebuild archive -scheme App -destination 'generic/platform=iOS' -archivePath build/App.xcarchive \
     -allowProvisioningUpdates -authenticationKeyPath AuthKey.p8 -authenticationKeyID KEYID -authenticationKeyIssuerID ISSUER
   xcodebuild -exportArchive -archivePath build/App.xcarchive -exportOptionsPlist ExportOptions.plist \
     -exportPath build/out -allowProvisioningUpdates -authenticationKeyPath AuthKey.p8 -authenticationKeyID KEYID -authenticationKeyIssuerID ISSUER
   ```

   `ExportOptions.plist` needs `method` = `app-store-connect` and `destination` = `upload`. `app-store` is deprecated. `-allowProvisioningUpdates` needs an account in Xcode settings or the App Store Connect API key flags. `altool --upload-app` still works for uploads. It is deprecated only for notarization, which moved to `notarytool` ([TN3147](https://developer.apple.com/documentation/technotes/tn3147-migrating-to-the-latest-notarization-tool)).
3. Build with Xcode 26 or later for iOS, tvOS, and visionOS uploads ([upload builds](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds)).
4. Know the free personal team limits before debugging signing. About 6 times the user was blocked by provisioning on a free team. Free teams get up to 3 devices, 3 apps per device, and 10 App IDs. Profiles, devices, and App IDs expire after 7 days. There is no App Store Connect, TestFlight, or notarization ([developer account](https://developer.apple.com/help/account/basics/about-your-developer-account)). Push, iCloud, Sign in with Apple, Game Center, and In-App Purchase are unavailable. App Groups, Keychain sharing, and HealthKit work ([supported capabilities](https://developer.apple.com/help/account/reference/supported-capabilities-ios)). Remove unavailable capabilities before the first build, then reinstall weekly.
5. visionOS app icons are layered: a background layer and one or two layers on top, laid out at 1024x1024 px, added as an image stack in Xcode ([app icons](https://developer.apple.com/design/human-interface-guidelines/app-icons)).
6. Keychain password prompts during agent test runs happened once. Inferred cause: codesign asks for the signing key on every run. Choose Always Allow for `codesign` in the prompt, or build simulator targets with `CODE_SIGNING_ALLOWED=NO`.
