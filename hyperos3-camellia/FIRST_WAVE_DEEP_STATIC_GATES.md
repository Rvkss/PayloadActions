# First-wave HyperOS app integration: deeper static gate review

Date: 2026-12-11

Source: read-only target/donor extraction inventory artifact from the successful ROM extraction workflow. Static analysis only.

## Executive decision

**No first-wave donor APK is approved for direct integration yet.** All five candidates are arm64, but MIUI framework references, permissions, signer relationship and service contracts remain unresolved. This report adds a second-level dependency and permission gate; it does not authorize copying.

## Candidate-by-candidate results

| Candidate | Missing target framework classes | Permission requests | Undefined in target permission XML inventory | APK-embedded native libs | Libs with unresolved direct dependencies |
|---|---:|---:|---:|---:|---:|
| Sound Recorder | 9 | 61 | 44 | 9 | 0 |
| File Explorer | 20 | 76 | 60 | 5 | 0 |
| Theme Manager | 23 | 72 | 53 | 12 | 0 |
| Gallery | 37 | 85 | 75 | 25 | 1 |
| WallpaperOS3 | 19 | 53 | 40 | 5 | 0 |

### Sound Recorder
- APK: `MIUISoundRecorderTargetSdk30Global.apk`; min SDK 33, target 35; arm64-v8a.
- Missing MIUI classes: `MiuiAudioPlaybackRecorder`, Xiaomi motion, account and backup APIs, MIUI Build/FeatureParser/HapticFeedback.
- 44 permission requests were not found in the target permission XML inventory. This is an inventory gap, not a direction to grant them. Audio playback capture permissions and AppOps/policy remain a hard blocker.
- Nine embedded native libraries had no unresolved direct DT_NEEDED entries in this scan. This does not prove JNI or runtime compatibility.
- No same-package target signer match was present in the 43-package signer comparison set; signer compatibility remains unproven.

### File Explorer
- APK: `MIUIFileExplorerGlobal.apk`; min SDK 26, target 35; arm64-v8a plus Java archive entries in the metadata.
- 20 missing classes cover MIUI mirror, theme/icon, account, telephony and MIUIX APIs.
- 60 permission requests were not found in target permission XML inventory.
- Five embedded native libraries had no unresolved direct DT_NEEDED entries. Runtime framework/service requirements remain blockers.

### Theme Manager
- APK: `MIUIThemeManagerGlobal.apk`; min SDK 27, target 36; arm64-v8a.
- 23 missing classes include ThemeResources, ThemeRuntimeManager, IconCustomizer, IPreloadedAppManager, theme constants, DRM, MIUI Build and telephony APIs.
- 53 permission requests were not found in target permission XML inventory.
- Twelve embedded native libraries had no unresolved direct DT_NEEDED entries, but theme resource service and framework coupling is unresolved.

### Gallery
- APK: `MIUIGalleryGlobal.apk`; min SDK 31, target 35; arm64-v8a.
- 37 missing classes include MiShare Binder interfaces, OneHop callbacks, mirror manager, backup, preloaded-app and display-feature APIs.
- 75 permission requests were not found in target permission XML inventory.
- One embedded library has unresolved direct dependencies: `libmialgo_utils.so` and `libxmi_slow_motion_mein.so`. Do not borrow camera/AI pipeline libraries from Beryl.

### WallpaperOS3
- APK: `WallpaperOS3.apk`; min SDK 33, target 37; arm64-v8a.
- 19 missing classes include Mimotion Binder service/callbacks, backup, preloaded-app, theme/icon, MIUI Build and haptics.
- 40 permission requests were not found in target permission XML inventory.
- Five embedded native libraries had no unresolved direct DT_NEEDED entries. This does not prove the camellia motion service exists.

## Cross-cutting blockers
- 133 donor APKs reference Xiaomi/MIUI types.
- 7,215 donor framework vendor classes are absent from the target framework scan.
- 900 donor ELF records have dependencies absent from target inventory; 114 machine mismatch records.
- 5,782 permission requests are not found in target permission XML inventory. Do not blanket-add allowlists or permissions.
- 43 matched package variants had zero certificate matches. Donor APKs must not be assumed platform-signed for the target.

## Recommended order
1. Sound Recorder is first for deeper manual review because it has the smallest missing-framework count and no direct native dependency gap in this scan. It is **not** install-ready: audio capture APIs, AppOps, permissions and Xiaomi account/backup dependencies remain blockers.
2. File Explorer next: native dependencies look self-contained in this scan, but 20 MIUI classes and mirror/theme/account services remain.
3. Theme Manager after a framework/theme-service plan; APK replacement alone cannot provide theme resources/runtime.
4. Gallery and WallpaperOS3 last: Gallery has unresolved native gaps and MiShare/mirror services; WallpaperOS3 needs Mimotion Binder service support that is not proven on camellia.
5. For every candidate, inspect manifest shared UID, persistent status, privileged permissions, shared libraries, exported components, signer, SELinux domain and Binder service provider before making a reversible patch.
6. Keep camellia camera, modem, IMS, audio HAL and all hardware-specific binaries from the camellia base.

## Static-analysis limitations
This audit does not resolve reflection, dynamic class loading, Binder registration, VINTF, SELinux runtime denials, install-time signature enforcement, hidden API behavior, JNI symbol imports, linker namespace visibility or hardware service semantics. A missing permission definition may exist outside the scanned XML; a resolved class can still call an absent service. Runtime tests remain mandatory.

## Gate
`automatic_copy_allowed=false` and `flashable_zip_allowed=false` remain unchanged. No APK, JAR, library, permission allowlist or service was copied into the target tree.
