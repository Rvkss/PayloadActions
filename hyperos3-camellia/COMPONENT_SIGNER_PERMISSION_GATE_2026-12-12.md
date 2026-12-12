# HyperOS 3 component signer and permission gate — 2026-12-12

Source: GitHub Actions extraction/inventory artifact from run 48802748638
Branch: hyperos3-camellia-port
Target: LineageOS 23.2 / Android 16, Redmi Note 10T 5G (camellia)
Donor: HyperOS 3 Android 16, beryl, OS3.0.303.0.WOQINXM

## Scope and interpretation

This is a static gate report, not an approval to copy, install, or package donor components. It joins the APK DEX dependency inventory, APK signer audit, permission-definition audit and ELF dependency audit. Static results do not prove runtime Binder, SELinux, VINTF, linker-namespace or device behavior.

The donor APK signer scan is complete for 354 APKs. The target scan is complete for 159 APKs. For the 43 package variants present on both sides, the audit reports zero certificate matches and 43 mismatches or unverified decisions. A valid donor signature only proves that the donor APK verifies against its own signer; it does not make it compatible with the target platform certificate, shared UID or privileged-app policy.

The permission audit records 8,306 permission requests across 354 donor APKs. It reports 5,782 requests whose permission definition was not found in the target XML inventory. This is an unresolved definition/ownership mapping, not proof that every such permission is absent from Android's runtime framework. The static parser reports zero privileged and zero signature-protected requests in this pass; those zeroes must not be treated as a blanket privilege approval.

The ELF audit reports 2,800 donor shared-object records, including 892 APK-embedded libraries; 900 donor records have at least one dependency name unresolved against the target inventory and 114 have ELF machine mismatches. Gallery has APK-embedded libraries with unresolved dependencies in the candidate-specific scan. No donor native library is approved for copying.

## Candidate gate summary

| Component | Missing target framework classes | Donor APK signer scan | Permission requests not defined in target XML inventory | APK native libraries | Gate |
|---|---:|---|---:|---:|---|
| Sound Recorder | 9 | Signature verifies; no target package counterpart | 44 / 61 | 9; 0 unresolved names | REVIEW ONLY |
| Theme Manager | 23 | Signature verifies; no target package counterpart | 53 / 72 | 12; 0 unresolved names | REVIEW ONLY |
| File Explorer | 20 | Signature verifies; no target package counterpart | 60 / 76 | 5; 0 unresolved names | REVIEW ONLY |
| Gallery | 37 | Signature verifies; no target package counterpart | 75 / 85 | 25; 1 unresolved record | BLOCK pending native + framework review |
| WallpaperOS3 | 19 | Signature verifies; no target package counterpart | 40 / 53 | 5; 0 unresolved names | REVIEW ONLY |
| Settings | 90 | Target/donor package match has certificate mismatch | 131 / 206 | 0 | BLOCK |
| SystemUI | 80 | Target/donor package match has certificate mismatch | 143 / 248 | 0 | BLOCK |
| HyperOS Launcher | 53 | No target package counterpart | 95 / 138 | 4; 0 unresolved names | BLOCK pending framework/service review |
| Security Center | 97 | No target package counterpart | 109 / 141 | 14; 0 unresolved names | BLOCK |

Counts are from the artifact's static reports. Settings and SystemUI have duplicate system/system_ext donor paths; the table shows one package-level summary and does not count duplicate paths as independent components.

## Integration decisions

1. Do not replace Settings or SystemUI APKs: their target counterparts have donor/target signer mismatches and large unresolved MIUI framework dependencies.
2. Do not wholesale port HyperOS Launcher: it has 53 missing framework classes and NetworkBoost/theme/mirror/motion dependencies.
3. Keep Security Center blocked: 97 missing classes and dependencies on Joyose, NetworkBoost and device-credential APIs.
4. Keep Camera and all camera HAL/vendor/native processing components camellia-native. Beryl camera stack is not portable to MT6833.
5. Continue first-wave app review only as isolated, reversible experiments after class-provider, Binder service, permission, signer/shared-UID, SELinux and native dependency mapping. A verified donor signature is not sufficient.
6. Do not copy donor permission XML, init RC, SELinux policy, overlays or native libraries wholesale.
7. Visual-only assets (wallpapers, icons, fonts, sounds) may be considered separately after file integrity, licensing, density and resource mapping checks. They do not justify replacing framework components.

## Hardware and India identity invariants

- Preserve camellia MT6833 kernel 4.14, vendor/ODM, modem/radio, firmware, boot chain, DTBO, camera/audio/sensor/display/power HALs and device-specific VINTF/sepolicy.
- Never import beryl MT6855-family kernel/vendor/ODM/modem/firmware/DTBO/vbmeta/boot/HAL/camera binaries.
- Keep India MIUI 14 V14.0.6.0.TKSINXM source blobs and the eight India-specific connectivity firmware hash overrides. Do not substitute Global or beryl firmware.
- Keep the M2103K19I / HWC=India / SKU=camellia mapping. Do not invent a product fingerprint; confirm live handset properties and derive the India product identity from the actual stock partitions.
- Jio 5G, VoLTE, IMS, dual-SIM and emergency calling remain mandatory release gates. Static inventory is not proof of radio compatibility.

## Build and release state

- Partial Android 16 source sync and selected shared patches passed in disposable CI source tree; this is not a complete source checkout.
- The 4 GB Dalvik profile and six selected shared patches were applied only in the disposable CI tree and recorded in the source-review artifact.
- Full LineageOS source sync/compile has not been completed. The available GitHub-hosted runner measured about 15 GiB RAM and 87 GiB free disk; the recorded build requirement is at least 64 GiB RAM and about 400 GiB fast free storage.
- No HyperOS framework/app merge, flashable ZIP, boot test or handset test has been completed.
- No flashing is authorized by this report. Automatic donor copy and flashable release gates remain disabled.
