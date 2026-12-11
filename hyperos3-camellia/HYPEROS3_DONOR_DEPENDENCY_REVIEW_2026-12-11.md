# HyperOS 3 donor dependency review — camellia Android 16

Date: 2026-12-11  
Source branch: `hyperos3-camellia-port`  
Target: unofficial LineageOS 23.2 / Android 16 for Redmi Note 10T 5G (`camellia`)  
Donor: Redmi Note 14 5G / POCO M7 Pro 5G (`beryl`), HyperOS 3 Android 16 India

## Scope and inventory

The latest successful extraction artifact reports 159 target APK packages and 287 donor APK packages. Both APK metadata scans are complete and have zero manifest parse errors. The donor has four empty stub APKs; these are not code-bearing app candidates.

Static port-priority policy:
- 5 first-wave static-review candidates
- 62 blocked for device/framework/telephony/camera/security integration risk
- 180 later-review candidates
- 64 optional Google app candidates

The first-wave label means "review first", not compatible or approved to copy.

## First-wave candidates and unresolved framework references

The DEX audit was improved to read JVM `.class` entries in framework JARs as class definitions and to treat resource-only APKs as valid archives rather than DEX parse failures. The refreshed report contains 133 donor APKs with Xiaomi/MIUI namespace type references, zero target framework scan errors, zero donor framework scan errors, and four APK scan errors (the four empty stubs).

| Candidate | min SDK | target SDK | MIUI/Xiaomi type refs | Referenced donor framework types absent from target framework |
|---|---:|---:|---:|---:|
| MIUI Sound Recorder (`com.android.soundrecorder`) | 33 | 35 | 8,462 | 9 |
| Theme Manager (`com.android.thememanager`) | 27 | 36 | 5,771 | 23 |
| File Explorer (`com.mi.android.globalFileexplorer`) | 26 | 35 | 2,618 | 20 |
| Gallery (`com.miui.gallery`) | 31 | 35 | 16,269 | 37 |
| Wallpaper OS3 (`com.miui.miwallpaper`) | 33 | 37 | 1,602 | 19 |

### Missing type families by candidate

**Sound Recorder (lowest missing-type count; not yet approved):**
- `Lmiui/media/MiuiAudioPlaybackRecorder;`
- `Lmiui/os/Build;`, `Lmiui/util/FeatureParser;`, `Lmiui/util/HapticFeedbackUtil;`
- Xiaomi motion and MIUI account/backup types.

**Theme Manager:**
- Theme engine types: `miui/content/res/ThemeResources`, `ThemeResourcesSystem`, `ThemeNativeUtils`, `ThemeRuntimeManager`, `IconCustomizer`, `ThemeCompatibility`.
- Theme manager constants, DRM, telephony and security-space APIs.
- `android/miui/Shell` and Xiaomi motion utility.

**File Explorer:**
- Xiaomi Mirror/PC-connect service APIs.
- MIUI theme/icon resource APIs, account, telephony and security-space APIs.
- `miui/internal/apireflect/ViewReflect`.

**Gallery:**
- MiShare/OneHop Binder interfaces and task types.
- Xiaomi Mirror manager APIs.
- MIUI backup, preloaded-app policy, display-feature, telephony and security-space APIs.
- MIUI Build, FeatureParser and HapticFeedback APIs.

**Wallpaper OS3:**
- Xiaomi Mimotion Binder service/callback interfaces.
- MIUI backup, preloaded-app policy, theme/icon resource APIs.
- MIUI Build, UserHandle, FeatureParser and HapticFeedback APIs.

Provider mapping points mainly to donor `system/framework/miui-framework.jar` (also mirrored under `system_ext/framework`), with some `miuix.jar` types. These donor framework implementations are not present in the target framework set. Simply copying the app APK would therefore leave unresolved runtime APIs.

## Broader donor-only component delta

| Component family | Target entries | Donor entries | Donor-only paths | Same-path hash differences |
|---|---:|---:|---:|---:|
| APK | 112 | 209 | 200 | 8 |
| Framework JAR | 45 | 75 | 70 | 5 |
| Overlay | 47 | 88 | 77 | 11 |
| Permission XML | 115 | 71 | 57 | 4 |
| Native library | 2,347 | 956 | 910 | 46 |
| Init config | 165 | 58 | 56 | 0 |

These counts are path/hash inventory differences, not a copy list. In particular, donor native libraries, init scripts, device overlays and telephony/camera components must not be transplanted from Beryl to MT6833 camellia.

## Decision and next gates

1. Keep the camellia LineageOS 23.2 Android 16 device/vendor/kernel/radio stack as the hardware base.
2. Do not transplant Beryl boot, vendor, modem, firmware, DTBO, fstab, init, HAL, camera/display overlays or native hardware libraries.
3. Continue with Sound Recorder as the first app for deeper static review, then File Explorer and Theme Manager. Gallery and Wallpaper require more framework/API work.
4. For every app, inspect all referenced MIUI classes, native `DT_NEEDED`/JNI dependencies, manifest shared libraries, signature/privileged permissions, overlays, SELinux service access and provider services before any packaging decision.
5. Keep Jio IMS/VoLTE/5G, camera, audio, Wi-Fi, Bluetooth, suspend, encryption and 4 GB memory pressure as device test gates.
6. No donor APK/framework is approved for installation or copying by this report. No flashable ZIP is authorized.

## Audit limitations

The dependency report is static DEX type-table and JAR class-entry analysis. It does not resolve reflection, dynamically loaded code, native JNI imports, hidden services, runtime binder contracts, signature checks, SELinux denials or actual device behavior. Missing-from-target-framework counts are a useful triage signal, not a complete runtime dependency proof.
