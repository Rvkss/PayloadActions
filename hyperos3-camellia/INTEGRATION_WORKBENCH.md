# HyperOS 3 camellia build integration workbench

This branch is a clean integration line created from the latest audited `hyperos3-camellia-port` head. It carries the source-sync and build orchestration tools from the separate workbench only after reviewing their manifests and CI contracts. The original port and old workbench branches remain unchanged.

## Objective and immutable device boundary

Build a LineageOS 23.2 / Android 16 base for Redmi Note 10T 5G India (`camellia`, M2103K19I, MT6833, 4GB RAM), then selectively integrate compatible HyperOS 3 user-space features from Redmi Note 14 5G India (`beryl`, OS3.0.303.0.WOQINXM). Beryl is an app/resource donor only, never a hardware base.

Never import Beryl boot/vendor/vendor_boot/odm/modem/radio/firmware/dtbo/vbmeta/kernel/HAL/camera/display binaries. Preserve exact India MIUI V14.0.6.0.TKSINXM vendor blobs, modem, firmware, RSC and the eight regional connectivity firmware differences. No blind APK/JAR replacement, signature bypass, broad permission grants or SELinux permissive mode.

## Work carried forward

- Read-only target/donor extraction and static inventories, signer/API/native/permission audits, India stock firmware/RSC/IMS analysis, kernel/DTB review and SystemUI/Settings source review are retained from the current port branch.
- Partial Android 16 source sync and six selected shared patches were previously applied successfully in a disposable CI tree (run 48936891572, artifact 16600457231). This is not a full source sync or ROM build.
- The 4GB Dalvik profile patch is pinned in this branch. Runtime memory tuning remains untested.
- The local manifest pins the camellia device/kernel/IMS projects and all six shared patch projects to exact commits.

## Controlled workflow

Use `tools/camellia-integration.sh` on a qualified x86_64 Linux host:

1. `preflight` checks at least 64 GiB RAM and 400 GiB free disk.
2. `sync` initializes/syncs the pinned LineageOS 23.2 source.
3. Extract proprietary blobs only from exact India M2103K19I stock/device source.
4. `integrate` checks exact shared project revisions and applies the 4GB profile plus six reviewed patches.
5. `build` refuses to start unless the 4GB profile and all six selected patches are present.

The current GitHub-hosted runner has about 15 GiB RAM and 87 GiB free disk, so it is not a full Android build host. Partial source CI validates selected project pins and patch application only.

## Feature integration policy

SystemUI, Settings, launcher, Camera, Security Center, telephony and first-wave HyperOS apps remain blocked for direct transplant. Keep the target-native providers and port isolated visual/resource behavior only after Android 16 resource IDs, overlayable policy, signer, Binder/service, permission, SELinux and native dependency contracts are established. The source-built camellia SystemUI/Settings overlays must preserve the side-fingerprint geometry and India telephony overlays.

No flashable package is produced or authorized by this workbench. Do not call static analysis or CI patch checks a runtime compatibility test. No flash to the user's daily handset; first boot and Jio IMS/VoLTE/5G testing must be on an expendable exact M2103K19I device after full build and review.
