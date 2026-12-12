# Run 45 — Exact missing-class family map for first-wave APKs
Date: 2026-12-12
Target: Redmi Note 10T 5G India M2103K19I / camellia
Source: existing Run 93 DEX dependency audit; no APK extraction or source sync repeated.
Branch: hyperos3-camellia-port

## Scope
Grouped the exact class descriptors already recorded as missing from the target framework for the five Run 42 candidates. This identifies shared Xiaomi framework feature families and helps avoid creating one-off shims for every APK. It is a static dependency-family map only; it does not claim a target implementation exists.

## Family map
| Candidate | Missing class count | Exact family signals |
|---|---:|---|
| Sound Recorder | 9 | MiMotion utility; Xiaomi account manager; MIUI backup framework; MIUI audio playback recorder; MIUI Build, FeatureParser and haptic APIs |
| Theme Manager | 23 | MiMotion; backup; theme manager constants; preloaded-app Binder manager; icon customization/theme resources/native/runtime manager; DRM; MIUI Build/UserHandle; cross-user; telephony; FeatureParser/haptics |
| File Explorer | 20 | MiMotion; Xiaomi mirror manager/menu Binder interfaces; account manager; icon/theme resources; internal ViewReflect; MIUI Build/UserHandle; cross-user; telephony; haptics |
| Gallery | 37 | MiShare Binder service/callback/task models; MiMotion utility; Xiaomi mirror manager/menu Binder interfaces; account/backup/preloaded-app APIs; display feature; MIUI Build; cross-user; FeatureParser/haptics/reflection |
| WallpaperOS3 | 19 | MiMotion mode-service Binder interfaces/callbacks; backup; preloaded-app Binder manager; icon/theme resources; MIUI Build/UserHandle; FeatureParser/haptics |

## Shared dependency clusters
1. **MiMotion** — referenced by all five apps. WallpaperOS3 additionally needs the MiMotion mode-service AIDL-style Stub/Proxy/Default and callback types; the other four reference MiMotionUtils.
2. **MIUI Build / FeatureParser / HapticFeedbackUtil** — recurring runtime utility APIs across the five candidates.
3. **Theme resource/icon APIs** — Theme Manager, File Explorer and WallpaperOS3; Gallery also references display feature customization.
4. **Cross-user / account / backup APIs** — Sound Recorder, Theme Manager, File Explorer, Gallery and WallpaperOS3 in varying combinations.
5. **Binder service families** — Gallery's MiShare and Mirror interfaces; File Explorer's Mirror interfaces; WallpaperOS3's MiMotion mode service; Theme Manager/WallpaperOS3's preloaded-app manager.

## Engineering decision
- Do not create empty Stub classes or no-op Binder shims: the presence of Stub/Proxy/Default descriptors indicates interface contracts and service behavior, not merely compile-time names.
- Do not import donor `miui-framework.jar`, donor theme resource implementation, MiShare, Mirror, MiMotion or preloaded-app services wholesale.
- Any future compatibility layer must be feature-scoped: determine which code paths are actually invoked, whether the feature can be disabled safely, whether a target Android API can replace it, and whether required Binder provider/service and permission contracts exist.
- The shared MiMotion/Build/FeatureParser/Haptic families may be investigated once as shared infrastructure rather than separately for each APK. No target-side provider implementation has yet been established by this report.
- Lowest API-count does not mean safe: Sound Recorder still requires MIUI audio playback/backup/account and powerful permissions (Run 44). It is only the smallest initial API research candidate, not approved for integration.

## Priority recommendation
1. Investigate Sound Recorder's optional MiMotion and MIUI audio playback/backup call sites to see whether these features can be disabled/replaced without breaking core recording.
2. Investigate WallpaperOS3's MiMotion mode-service dependency separately; do not ship dynamic/depth wallpaper service until its Binder service exists.
3. Defer Theme Manager, File Explorer and Gallery until theme resource, mirror/MiShare and privileged service families have an implementation plan.
4. Reuse Run 93 exact class list and this family map; do not rerun broad grep/source sync.

## Limits and status
This report maps exact missing class names and their functional family from class/package names. It does not inspect method-level call sites, prove optionality, find target-side service implementations, or validate runtime behavior. No app, framework JAR, Binder service, library, permission or policy was copied.
Run 45 class-family mapping: DONE. Method-level call-site and target replacement proof: OPEN. ROM integration/build/ZIP/flash/device test: NOT DONE.
