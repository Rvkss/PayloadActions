# Run 61 — HyperOS 3 donor DEX dependency findings

Date: 2026-12-11
Target: LineageOS 23.2 Android 16, Redmi Note 10T 5G / camellia
Donor: HyperOS 3 Android 16, Redmi Note 14 5G / beryl
Workflow: https://github.com/Rvkss/PayloadActions/actions/runs/48782027183
Artifact: `camellia-rom-extraction-inventory` (run 61)

## Extraction and static scan results

- Target and donor logical partitions were extracted read-only.
- Target APK paths: 159; package identities parsed: 159; parser errors: 0; partial metadata: 103.
- Donor APK paths: 384; package identities parsed: 321; hard metadata errors: 59; zero-byte stubs: 4; partial metadata: 46.
- Donor-only APK package variants ranked: 281 (5 first-wave static-review candidates, 51 device-critical blocked, 143 later review, 82 optional GApps).
- Target framework JARs: 45; donor framework JARs: 116.
- Target framework class definitions: 61,039; donor framework class definitions: 94,786.
- 119 donor APKs contain references to Xiaomi/MIUI-specific DEX types.

The scan is static only. It does not resolve reflection, native linker dependencies, signing certificates, SELinux, privileged permission allowlists or runtime behavior.

## First-wave app review — not installation approval

| App | MIUI framework classes missing from target | Vendor type references unresolved across target classes |
|---|---:|---:|
| Theme Manager | 23 | 42 |
| Wallpaper | 19 | 12 |
| Gallery | 39 | 64 |
| File Manager | 29 | 42 |
| Sound Recorder | 9 | 56 |

The clock package is already present in the target package set and is not donor-only.

Examples of missing API namespaces include `miui.content.res.*`, `miui.os.Build`, `miui.util.FeatureParser`, `miui.security.*`, `com.xiaomi.mimotion.*`, `com.xiaomi.mirror.*` and `com.miui.mishare.*`. The Gallery and File Manager additionally reference Xiaomi account/privacy and MiCloud SDK classes that are not found in the target's extracted APK/JAR class definitions.

## High-risk components

The largest observed donor framework API gaps include:
- MtkTeleService: 305 missing donor-framework vendor classes.
- Xiaomi AICR: 127.
- MIUI Camera: 126.
- MIUI SystemUI: 111.
- Security Center: 108.
- Settings: 104.
- MIUI Launcher: 67.

These are not candidates for direct copying. SystemUI, launcher, Settings, telephony, camera, security, power and fingerprint integrations remain blocked until their complete dependency graphs and device-specific services are reconciled.

## Port decision

**No donor APK or framework JAR is approved for direct transplantation.** The 5 first-wave apps are only candidates for deeper static dependency review. The donor's MIUI framework surface is materially larger than the target's, and the current report demonstrates missing APIs even for ordinary-looking user-facing apps.

The donor Beryl hardware stack remains incompatible with camellia (MT6855/kernel 6.12/PowerVR versus MT6833/kernel 4.14/Mali). Do not transplant Beryl vendor, kernel, modem, firmware, boot, DTBO, preloader or hardware HAL binaries.

The next compatibility pass maps every missing MIUI class back to the donor provider JAR, so we can see which API libraries form the smallest dependency sets. Even that provider map will be a review aid, not proof that donor framework JARs can be safely copied.

Automatic merge remains disabled. Flashable ZIP remains unauthorized.


## Refreshed parser and dependency audit (workflow run 76, 2026-12-11)

This update supersedes the earlier APK/DEX counts above where they differ. The newer extraction used the improved parser that reads both DEX and ordinary JVM `.class` entries in framework JARs and treats resource-only APKs as normal rather than DEX failures.

- Target: 159 APK paths, all 159 package identities parsed; 0 parse errors and 0 partial metadata.
- Donor: 358 APK paths; 354 non-empty APKs parsed, 4 zero-byte stubs identified; 287 unique package identities; 0 metadata parse errors and 0 partial metadata.
- Framework JARs: target 45, donor 146. Target framework class definitions: 61,039; donor framework class definitions: 29,196; donor Xiaomi/MIUI framework class definitions indexed: 7,215.
- 133 donor APKs contain Xiaomi/MIUI DEX type references.
- DEX dependency scan errors: 0 target archive errors, 0 framework JAR errors. The only four donor APK archive errors are the same four zero-byte stubs already explicitly identified by the APK metadata parser; they are not usable apps.

The first-wave queue remains **review only**:
| Candidate | Missing target MIUI/framework types | Requested permissions |
|---|---:|---:|
| Sound Recorder | 9 | 61 |
| Theme Manager | 23 | 72 |
| File Manager | 20 | 76 |
| Gallery | 37 | 85 |
| HyperOS Wallpaper | 19 | 53 |

The largest provider buckets are `miui-framework.jar`, `miui-services.jar`, `xiaomi-framework.jar`, `mi-conscrypt.jar`, `NetworkBoost.jar`, `miui-cameraopt.jar` and `mi-okhttp.jar`. These are framework/service dependencies, not standalone app libraries. Adding them wholesale would introduce cross-device services, permissions, SELinux, native and binder dependencies that have not been reconciled.

**Decision unchanged:** no donor APK, framework JAR, native library, overlay, init script or permission XML is approved for direct copying. The five candidates are not installation approvals; all have substantial permission surfaces and missing MIUI APIs. SystemUI, Settings, Camera, Gallery, Security, telephony and launcher remain blocked pending dependency and hardware review.

Artifact: `camellia-rom-extraction-inventory`, workflow run 76, artifact ID `16524696106`. Static analysis only; no files were copied into a ROM.
