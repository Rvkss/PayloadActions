# Run 46 — Target-native fallback app inventory for blocked HyperOS candidates
Date: 2026-12-12
Target: Redmi Note 10T 5G India M2103K19I / camellia, Android 16 / LineageOS 23.2
Source: existing Run 93 package/component inventory and Run 42–45 reports; no extraction or source sync repeated.
Branch: hyperos3-camellia-port

## Scope
Identify already-present target-side apps that can preserve baseline user functionality while Xiaomi-specific donor apps remain blocked. This is not a UI parity claim and does not approve any donor APK.

## Existing target candidates
| User-facing function | Target package / path | Observed target version | Assessment |
|---|---|---|---|
| Audio recording | org.lineageos.recorder — product/app/Recorder/Recorder.apk | versionName 16, versionCode 36, target SDK 36 | Existing Android 16-native recorder is the safest baseline. It requests ordinary recording/foreground/location/phone-state permissions; compare exact runtime permission behavior later. |
| Gallery/photo viewing | com.android.gallery3d — product/app/Gallery2/Gallery2.apk | package metadata parse warning; target app present | Target gallery app exists; exact package metadata needs aapt2 reparse from source APK before policy changes. Prefer retain target app rather than transplant MIUI Gallery. |
| File browsing / document picking | com.android.documentsui — system/priv-app/DocumentsUI/DocumentsUI.apk | versionName 16, versionCode 36, target SDK 36 | Android DocumentsUI provides SAF/document browsing, not a full Xiaomi File Explorer replacement. Keep as system document provider; do not claim feature parity. |
| Wallpapers | com.android.wallpaper and com.android.wallpaper.livepicker — target system packages | present in target package inventory | Native wallpaper picker/live wallpaper route exists. Static images, if licensed and packaged later, can be offered through target wallpaper framework; no HyperOS carousel/depth parity. |
| Theme/customization | com.android.customization.themes and com.android.wallpaper; org.lineageos.overlay.customization.blacktheme; system_ext/priv-app/ThemePicker/ThemePicker.apk | target ThemePicker present; package metadata has resource parser warnings | Android/LineageOS ThemePicker and overlays already provide a target-native customization path. This is not equivalent to MIUI Theme Store, icon/resource engine or online theme service. |

## Run 42–45 cross-check
- Sound Recorder: 9 missing Xiaomi classes plus Run 44 high-impact privileged/cross-user/audio permission requests. Target-native LineageOS Recorder is a strong baseline fallback; no donor app required to preserve recording functionality.
- Gallery: 37 missing Xiaomi classes, 2 unresolved native dependencies, 85 requested permissions and 212 manifest components (106 exported). Keep target Gallery2; donor Gallery is lowest priority.
- File Explorer: 20 missing Xiaomi classes and extensive mirror/theme/account dependencies. DocumentsUI only covers SAF/document selection; a separate full file-manager app may be needed if desired, but do not import donor app without API closure.
- WallpaperOS3: 19 missing classes including a MiMotion Binder service contract. Keep target wallpaper picker; optional static wallpaper images may be integrated only after license/provenance and resource registration are cleared.
- Theme Manager: 23 missing classes, theme-resource engine and privileged component dependencies. Keep target ThemePicker; do not transplant donor Theme Manager or its framework JARs.

## Decision
1. Preserve the Android 16 target-native Recorder, Gallery2, DocumentsUI, Wallpaper picker and ThemePicker as baseline providers.
2. Do not replace them with the five blocked donor APKs.
3. For HyperOS appearance, prioritize independent static visual assets and carefully scoped resource/overlay work only after licensing, overlayable, resource-ID and SELinux checks.
4. A future full file manager is optional; DocumentsUI must not be misrepresented as a full file manager.
5. Do not build fake MIUI APIs or no-op Binder stubs solely to force donor APK installation.

## Limits
Inventory presence does not prove app runtime correctness on M2103K19I. Gallery2 and ThemePicker have aapt resource metadata warnings in the existing static metadata; they require aapt2 reparse before any policy or replacement decisions. This report does not test UI, media codecs, camera integration, wallpaper crop/lockscreen behavior, theme overlays or storage permissions on the handset.

## Status
Run 46 target-native fallback inventory: DONE. Exact runtime and UI tests: NOT TESTED. No donor app or resource copied. No ROM integration, build, ZIP, flash or device test performed.
