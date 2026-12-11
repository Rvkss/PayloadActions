# RUN 87 — First-wave HyperOS APK dependency blockers

This supplements `RUN87_HYPEROS3_PORT_TRIAGE.md`. "First wave" means review priority only; it is not a green light to copy or install.

Static DEX type-reference scan results for the five ranked candidates:

| Package | Missing target framework types referenced by APK | Native dependency gaps | Initial disposition |
|---|---:|---:|---|
| `com.android.soundrecorder` | 9 | 0 | Hold; MIUI audio/backup APIs absent |
| `com.android.thememanager` | 23 | 0 | Hold; MIUI theme/resource/customization APIs absent |
| `com.mi.android.globalFileexplorer` | 20 | 0 | Hold; Xiaomi mirror/account/backup APIs absent |
| `com.miui.gallery` | 37 | 1 | Hold; MiShare/Xiaomi framework and native dependency |
| `com.miui.miwallpaper` | 19 | 0 | Hold; MiMotion/MIUI backup/preload APIs absent |

All five APKs are arm64 candidates in the donor metadata. Their static native-library scan found no machine mismatch for these five packages; that does not establish Android API, SELinux, permission, service, or runtime compatibility.

Additional high-impact findings:

- The donor/target signer comparison has zero certificate matches among 43 matched package variants. Replacing same-package AOSP/Lineage apps with donor APKs may break platform signature permissions, shared UID assumptions, update ownership or privileged behavior.
- The DEX scan found 133 donor APKs referencing vendor-specific framework types. The five ranked candidates are not exceptions.
- The permission audit found 5,782 donor permission requests not defined in the target permission XML inventory. Each permission must be traced to its actual owner and enforcement before packaging.
- The donor contains a large set of HyperOS-specific native libraries. The ELF scan reports 900 libraries with dependencies absent from the target inventory and 114 machine mismatches overall. Do not transplant donor system/vendor libraries wholesale.

## Engineering decision

Do not stage these five APKs as-is. Continue by separating features into:

1. **Resource-only candidates:** static wallpapers, sounds, icons, fonts and carefully reviewed non-executable assets, after checking licensing, format, density and overlay target.
2. **AOSP-compatible apps:** only apps whose DEX references, native ABI, signatures, permissions and service dependencies can be satisfied without the beryl hardware stack.
3. **Framework-coupled features:** SystemUI, Settings, Theme Manager, Gallery, Security Center, Camera and telephony components. Treat as blocked until their Xiaomi framework/service dependency graph can be ported or replaced compatibly.

The target remains camellia-native for kernel, vendor, odm, modem, firmware, device overlays and hardware services. This report is static triage, not a runtime test or a build approval.
