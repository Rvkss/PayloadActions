# Camellia modular HyperOS-style integration status — 2026-12-12

## Current repository state
- Repository: Rvkss/PayloadActions
- Branch: hyperos3-camellia-integration-carryforward
- Previous modular batch parent: f36bbe8cf6b59e7fa3a9159f4eb65ac11631d9a0
- Latest verified code HEAD before this status/checkpoint update: 00b9d81bd8ee839c05e221923fc657c80493a9a8

## Previously completed
- Static manifest assertion corrected from 7 to 8.
- Launcher v2.3 HyperOS-style visual update built successfully (artifact 16611092807).
- Static validation and modular launcher workflow run 48961924798 passed.
- The launcher is not rebuilt in this UI RRO batch.

## UI RRO work completed in this batch
1. Reused the device tree's existing vendor SystemUIOverlayCamellia and SettingsOverlayCamellia modules, already included in device.mk and PRODUCT_ENFORCE_RRO_TARGETS.
2. Added patch 0004 to define a narrow vendor overlayable policy for 12 existing SystemUI Quick Settings color/dimension resources.
3. Added patch 0005 to define a narrow vendor overlayable policy for 14 existing Settings homepage/card color/dimension resources.
4. Added patch 0006 to set explicit overlayable target names and add the matching visual resource overrides to the existing camellia RRO modules.
5. Added exact source pins for frameworks/base, packages/apps/Settings and the camellia device tree.
6. Added a sparse-source validation workflow and an independent parallel AAPT2 RRO packaging job.
7. Added a source map of the real QS implementation entry points. The full HyperOS Control Center behavior/layout is not implemented in this batch.

## Latest verified CI
- Workflow run 48963578678: SUCCESS.
  - source-patch-validation: SUCCESS
  - overlay-package-build: SUCCESS
- Source pins:
  - frameworks/base: 9267ac4a5fd7a2480466c486f956b5c1698b147d
  - packages/apps/Settings: 252409ee930c9f002fe63f7abc339cb61897e63a
  - device/xiaomi/camellia: b66891910372565684035903164a1aadb916cd69
- Source validation artifact 16612092663, SHA-256 sha256:5682b337769b7abc9634a277db4798704e7e9ab8c5288ebbcc0d3aa13dbe4c1d.
- RRO APK artifact 16612127243, SHA-256 sha256:f7e11f5212367c00dd4c40e036181525c49ae72c27b79e2625cd57761a823a3d.

## APK checksums
- SystemUIOverlayCamellia.apk: 6f029b2ffcd905a5baef39e5fb1f525649e87d83d13b98f4eb8b6229f1b897cd
- SettingsOverlayCamellia.apk: 4bb72c6bb314e93c1075d6e3c0f0ce217cdb35bbbdd25a0cc6fe32f0a30c892f

Both are test-key signed. They are not platform-signed and have not been installed or activated.

## Safety and scope
- Existing side-fingerprint sensor coordinate resources remain unchanged and passed the source check.
- Existing camellia RRO product wiring remains unchanged and passed the source check.
- No beryl SystemUI/Settings/launcher/framework JAR or hardware partition was transplanted.
- No framework android overlay is included.
- RROs only adjust exposed QS and Settings resources. They do not create a new Control Center hierarchy, gestures or behavior.
- No idmap2/runtime overlay test, phone test, complete ROM build, flashable ZIP or handset flash has occurred.
- Jio 5G/VoLTE, IMS/RIL, camera, audio, Wi-Fi/Bluetooth and sensors remain release gates.

## Next work (do not repeat completed work)
1. Inspect exact Android 16 active QS feature-flag path and plan a source-level Control Center renderer/layout behind a feature flag with stock fallback.
2. Implement only after selecting the active legacy/Compose QS path and defining preserved QSHost/tile/brightness/media/privacy/footer/notification contracts.
3. Build SystemUI and dependent tests from a complete pinned source environment; do not claim compile/runtime success until the real job passes.
4. Integrate the validated RRO source patches into the full ROM source build and later run idmap2/OverlayManager checks against the exact compiled target APKs.
5. Do not flash the phone until full boot, telephony/IMS/Jio and hardware release gates pass.

## Copy/paste continuation command
HYPEROS 3 CAMELLIA — CONTINUE FROM UI RRO BATCH

Repository: Rvkss/PayloadActions
Branch: hyperos3-camellia-integration-carryforward
Latest verified code HEAD before checkpoint update: 00b9d81bd8ee839c05e221923fc657c80493a9a8
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_UI_RRO_BATCH.md

Completed:
- Launcher v2.3 built already; do not rebuild without launcher source changes.
- SystemUI/Settings vendor overlayable source patches 0004/0005 applied and validated.
- Device RRO patch 0006 applied; explicit targetName set.
- 12 SystemUI and 14 Settings target resources verified against exact pinned Android 16 source.
- Fingerprint geometry and existing device RRO product wiring preserved.
- Both SystemUI and Settings RRO APKs compiled, zipaligned and test-key signed.
- Workflow 48963578678 SUCCESS.
- RRO artifact 16612127243; source validation artifact 16612092663.
- SystemUI SHA256 6f029b2ffcd905a5baef39e5fb1f525649e87d83d13b98f4eb8b6229f1b897cd.
- Settings SHA256 4bb72c6bb314e93c1075d6e3c0f0ce217cdb35bbbdd25a0cc6fe32f0a30c892f.

Next:
- Implement actual Control Center source/layout separately, behind a feature flag and stock fallback.
- First inspect active QS legacy/Compose feature path and preserve QSHost, tiles, brightness, media, privacy, footer and shade gesture contracts.
- Then full SystemUI build/tests, idmap2/OverlayManager validation, full ROM integration and hardware tests.
- No donor SystemUI/Settings/MiuiHome/framework JARs; no beryl hardware partitions.
- No phone flash before all release gates pass.

At every pause update this checkpoint and provide a fresh continuation command. Do not repeat completed audits or imply background work.
