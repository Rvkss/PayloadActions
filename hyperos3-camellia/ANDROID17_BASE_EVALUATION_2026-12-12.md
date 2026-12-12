# Camellia Android 17 base evaluation — 2026-12-12

## Scope
This is a separate evaluation track. It does not replace or modify the active Android 16 integration branch or its workflow.

- Repository: Rvkss/PayloadActions
- Evaluation branch: hyperos3-camellia-android17-evaluation
- Branch created from: 8d2f2704785f66c77ace2a4b5d1b848c91025d28
- Device: Redmi Note 10T 5G India, M2103K19I, codename camellia
- Current phone firmware baseline: MIUI 14 / Android 13, V14.0.6.0.TKSINXM

## Verified Android 17 donor/base candidate
Official upstream release page:
https://github.com/cristidclxvi/android_device_xiaomi_camellia/releases

Release: LineageOS 24.0 (Android 17) for camellia — 20261210
Asset: lineage-24.0-20261210-UNOFFICIAL-camellia.zip
SHA-256: 8865ae1f9506b615dccace56d6955b9541639c02dffadd0869a3e5c13f2252bb
Release tag: 24.0-20261210
Device tree branch: lineage-24.0
Device tree commit: 7c14673
Kernel branch: lineage-24.0
Kernel commit: 6c9a9f966a08
Connectivity modules branch: lineage-24.0
Connectivity modules commit: edb6d7d

Upstream README identifies M2103K19I as a supported model variant, but explicitly says the maintainer tests on M2103K19C only; the India models are expected to work but have no direct report. The release notes report 5G, VoLTE, calls/SMS, Wi-Fi, Bluetooth audio, GPS, fingerprint and cameras tested on M2103K19C. This is not proof of M2103K19I-specific operation.

The Android 17 tree uses MIUI 14 V14.0.6.0 proprietary blobs and requires the matching MIUI 14 V14.0.x firmware family. Android 17 GApps package, if used, must be MindTheGapps 17.0.0 arm64. Returning to Android 16 requires a full data wipe. The upstream install guide warns to use its included recovery in boot.img (camellia has no recovery partition), and never relock the bootloader while using its test-signed boot/vbmeta.

## Android 16 Run #8 status at checkpoint
Run: https://github.com/Rvkss/PayloadActions/actions/runs/48970584739
Commit: 8d2f2704785f66c77ace2a4b5d1b848c91025d28
- Stage 1A: PASS
- Stage 1C: PASS (cached LineageOS 23.2 target APKs extracted and artifact uploaded)
- Stage 1D: PASS
- Stage 1B: FAIL — Maven Central returned HTTP 429 for com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.pom
- Stage 2E: FAIL — emulator did not become available within 600 seconds; adb wait-for-device exited 124 before idmap2 ran
- Stage 2F: SKIPPED
No idmap2 mapped-entry counts and no Magisk ZIP were produced.

Artifacts from Run #8:
- camellia-lineage-23.2-prebuilt-targets (artifact ID 16615525572)
- camellia-rro-apks-api36 (artifact ID 16615042587)

## Immediate work plan
1. Keep Android 16 branch and pipeline intact. Fix Stage 1B dependency fetch resiliency (retry/backoff and/or Gradle repository fallback; avoid changing launcher source for an upstream HTTP 429).
2. Fix Stage 2E emulator startup deterministically (inspect emulator log and KVM availability; use a supported boot path or run idmap2 in a suitable Android 16 system environment). Do not claim mappings until idmap2 actually runs and counts are captured.
3. On this separate branch, add Android 17 target metadata and a reproducible acquisition/checksum step for the pinned 20261210 release. Inspect its actual system/product/system_ext APK package names and partition layout before adapting the overlay pipeline.
4. Compare Android 16 vs Android 17 SystemUI, Settings and framework resource tables; do not reuse mappings across Android versions.
5. Select the base only after the Android 17 target APKs can be extracted and resource mapping is verified. Prefer Android 17 if it yields valid integration without weakening device-specific vendor/kernel/modem/IMS preservation.
6. Preserve the camellia device kernel, vendor, modem, firmware, IMS/VoLTE/5G and SELinux policy. Do not import beryl hardware partitions or donor kernel/vendor/modem.
7. Do not flash the phone or produce an install claim from CI-only evidence.

## Sources
- Android 17 release and checksum: https://github.com/cristidclxvi/android_device_xiaomi_camellia/releases
- Device tree Android 17 branch: https://github.com/cristidclxvi/android_device_xiaomi_camellia/tree/lineage-24.0
- Install instructions: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-24.0/docs/INSTALL.md
- Kernel source branch: https://github.com/cristidclxvi/android_kernel_xiaomi_camellia/tree/lineage-24.0
- Connectivity modules: https://github.com/cristidclxvi/android_kernel_modules_xiaomi_camellia/tree/lineage-24.0
