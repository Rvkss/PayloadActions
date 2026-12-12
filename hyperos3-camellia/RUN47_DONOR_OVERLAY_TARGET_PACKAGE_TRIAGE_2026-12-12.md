# Run 47 — Donor overlay target-package compatibility triage
Date: 2026-12-12
Target: camellia / Android 16 LineageOS 23.2; donor: HyperOS 3.1 beryl India
Branch: hyperos3-camellia-port
Inputs: Run 93 `overlay-static-audit.json`, `target-apk-static-metadata.json`, `component-inventory.json`. No ROM extraction or source sync repeated.

## Method
Cross-referenced each donor overlay's manifest `android:targetPackage` (where parsed) against the exact target APK package inventory. This is a coarse package-presence gate only. It does not validate targetName/overlayable policy, resource names/types/IDs, RRO priority, partition placement, signing, SELinux, framework behavior or runtime.

## Results
- Donor overlays reviewed: 88.
- 11 overlay names overlap target overlay names; none are byte-identical (Run 43/previous overlay inventory).
- A substantial subset explicitly targets Xiaomi-only packages absent from the target APK package inventory:
  - `com.miui.miwallpaper`: MIWallpaperOverlay, MiuiBerylInLockscreenOverlay, MiuiCustomizeLockscreenOverlay, MiuiDefaultLockscreenOverlay, MiuiGlobalLockscreenOverlay, MiuiLundunLockscreenOverlay, MiuiPOCOLockscreenOverlay, MiuiQRLockscreenOverlay.
  - `com.miui.rom`: MiuiFrameworkResOverlay, MiuiFrameworkTelephonyResOverlay.
  - `com.miui.system`: MiuiSystemSdkResOverlay.
  - `com.miui.securitycore`: MiuiSecurityCoreOverlay.
  - `com.miui.miwallpaper` / `com.miui.phone` / `com.xiaomi.bluetooth`: donor-specific services/packages also absent from target inventory.
  - `com.android.thememanager`: MiuiThemeManagerGlobalOverlayTest targets a donor Theme Manager package not present in target.
- Several donor overlays target common Android packages (android, SystemUI, Settings, Telecom, Phone, SettingsProvider). Presence of a target package is not evidence of resource compatibility; these overlays can alter critical framework, telephony, permission, navigation, Settings and SystemUI behavior.
- A few overlays target APEX/module package names not present in the static target APK list (for example Google/NetworkStack/Wi-Fi module packages). This inventory cannot decide whether those modules are present through APEX or supplied by another partition.

## Decision
1. **Reject direct transplant of overlays targeting absent Xiaomi packages** unless the exact target package and its compatible implementation are separately integrated and validated.
2. **Do not approve overlays targeting common Android packages by targetPackage alone.** Require exact target resource/overlayable diff, resource type/value comparison, targetName check, RRO partition/priority, signing and compiled overlay policy.
3. Keep all donor overlays out of the ROM for now. Preserve target overlays and device overlays.
4. Prioritize source-built, narrowly scoped camellia/LineageOS overlays for visual changes rather than donor APK overlay transplant. Build them against exact Android 16 target resources and validate with aapt2/overlayable checks.
5. Do not import donor telephony, Bluetooth, Wi-Fi, permission-controller, wallpaper or framework overlays into camellia merely because the package name appears plausible.

## Limits / status
This is a static manifest package-presence triage, not an overlay compile test. Some absent package names may be APEX/module-provided; these require an independent module inventory. No donor overlay copied, installed, enabled or compiled. No ROM build/ZIP/flash/device test performed.
