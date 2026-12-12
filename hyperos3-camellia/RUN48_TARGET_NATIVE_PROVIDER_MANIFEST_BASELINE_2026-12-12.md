# Run 48 — Target-native provider manifest and attack-surface baseline
Date: 2026-12-12
Target: camellia Android 16 / LineageOS 23.2
Inputs: existing Run 93 `target-apk-static-metadata.json` and `donor-apk-static-metadata.json`; no re-extraction or source sync.
Branch: hyperos3-camellia-port

## Exact target-side providers
| Function | Target package/path | Version / target SDK | Requested permissions | Components / exported |
|---|---|---:|---:|---:|
| Recorder | `org.lineageos.recorder` / product/app/Recorder | 16 / 36 | 9 | 7 / 2 |
| Gallery | `com.android.gallery3d` / product/app/Gallery2 | 1.1.40030 / 29 | 21 | 36 / 4 |
| SAF and file picker | `com.android.documentsui` / system/priv-app/DocumentsUI | 16 / 36 | 19 | 17 / 11 |
| Wallpaper + customization UI | `com.android.wallpaper` / system_ext/priv-app/ThemePicker | 16 / 30 | 22 | 13 / 6 |
| Theme stub | `com.android.customization.themes` / product/app/ThemesStub | 16 / 31 | 0 | 0 / 0 |

The static metadata parser used manifest fallback for aapt badging non-zero on Gallery2, Recorder and ThemePicker, but successfully recovered package, permissions and components with `metadata_partial=false`; there are no parser-level errors in the target inventory. Do not treat badging non-zero as proof the APK is corrupt. Aapt2 reparse remains desirable before resource-level integration.

## Donor app comparison (existing Run 44/45 counts)
- MIUI Sound Recorder: 61 permissions, 67 components, 37 exported; target Recorder is 9 permissions, 7 components, 2 exported.
- MIUI Gallery: 85 permissions, 212 components, 106 exported; target Gallery2 is 21 permissions, 36 components, 4 exported.
- MIUI File Explorer: 76 permissions, 102 components, 37 exported; DocumentsUI has 19 permissions, 17 components, 11 exported, but is only SAF/document browsing and not equivalent to a full file manager.
- WallpaperOS3: 53 permissions, 16 components, 13 exported; target ThemePicker/wallpaper provider is 22 permissions, 13 components, 6 exported.
- Target ThemesStub is only a stub package and must not be described as a full theme engine or store.

## Security and integration decision
1. Retain target-native providers as default baseline; do not add donor privileged permissions, exported components, allowlists or shared UIDs to imitate donor app behavior.
2. Donor APKs have a much broader permission/component surface than target providers. Any future donor app would need a per-feature justification, component/exported review, signature and shared-UID proof, privileged permission allowlist review, SELinux domain, framework API closure, native dependency closure and exact-device runtime tests.
3. Gallery and Sound Recorder donor APKs remain blocked; WallpaperOS3 and Theme Manager remain blocked; File Explorer remains optional and DocumentsUI is not a replacement for full file management.
4. No donor APK or permission XML is approved or copied. This is a static baseline only, not a runtime security certification.

## Status
Run 48 DONE. No ROM integration, full build, flashable ZIP, phone flash, boot test or M2103K19I/Jio runtime test performed.
