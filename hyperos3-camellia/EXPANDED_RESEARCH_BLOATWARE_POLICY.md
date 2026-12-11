# Expanded Research: HyperOS Components, IMS and Bloatware

Date: 2026-12-11
Target: Redmi Note 10T 5G India (camellia / M2103K19I), MT6833, 4 GB RAM.
Project direction: Android 16 camellia target base + carefully selected HyperOS 3 userspace components.

## New research leads

### A. HyperOSP — reuse AOSP implementations already present in HyperOS
- Repository: https://github.com/Axiaobo7788/HyperOSP
- README: https://github.com/Axiaobo7788/HyperOSP/blob/main/README.md
- Type: experimental LSPosed project, not a ROM port.
- Interesting approach: keep Xiaomi hardware/vendor services and selectively route individual UI surfaces to AOSP implementations that are already shipped inside HyperOS. The README documents a Quick Settings experiment and AOSP fallback paths for photo/file picker on a Xiaomi 15 Pro HyperOS 3 build.
- Potential use for our project: when inspecting the beryl HyperOS donor, identify AOSP classes/components already bundled alongside Xiaomi UI. Reusing compatible AOSP implementations or resources may be safer than copying an entire SystemUI APK.
- Limitations: tested on a different Qualcomm device, different HyperOS build and runtime environment. Its LSPosed hooks are not automatically suitable for a clean AOSP-based camellia ROM. Treat as architectural research only; inspect licensing and each hook before reuse.

### B. OneOS HyperOS package inventory and debloat map
- Repository: https://github.com/fahadalijaved/OneOS
- HyperOS package inventory: https://github.com/fahadalijaved/OneOS/blob/main/docs/debloat/hyperos.tsv
- Type: package-level inventory for two HyperOS builds, with package names, labels, risk ratings, reasons, install paths, configuration references, UIDs, bindings and boot receivers.
- Potential use: build a much more informed bloatware/dependency audit. The file explicitly identifies packages that look optional but are referenced by framework resources, permission XML, shared UIDs, default roles or boot receivers.
- Critical limitation: this inventory is for OneOS's inspected HyperOS builds (lhasa/hongkong), not our beryl OS3.0.303.0.WOQINXM donor. Its green/yellow/red labels must NOT be copied as a removal list for our ROM. Rebuild the inventory from the exact donor and classify every package against our final chosen feature set.
- Particularly important examples: telephony/MMS, NetworkStack, FusedLocation, system UID helpers, updater, Setup/managed provisioning and MediaProvider dependencies are not casual removal candidates.

### C. Universal Android Debloater Next Generation (UAD-NG)
- Repository: https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation
- Package database: https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation/blob/main/resources/assets/uad_lists.json
- Value: community-maintained package metadata with removal categories and dependency/neededBy fields; useful as a second opinion for generic AOSP and OEM package classification.
- Limitations: generic database, not a verified camellia/beryl ROM dependency graph. Do not directly apply its package classifications to a system image. Some packages marked safe elsewhere can be critical on a specific device/ROM.

### D. Android 16+ MediaTek IMS common implementation
- Candidate repository: https://github.com/xiaomi-mediatek-devs/android_vendor_mediatek_ims
- Branch: `android-16`
- Maintainer/source: https://github.com/techyminati/android_vendor_mediatek_ims
- README claims AOSP 16 compatibility and VNDK S+ vendor compatibility; Apache-2.0.
- Potential value: may simplify MTK IMS integration and avoid scattered ELF dependencies on suitable vendor stacks.
- Critical limitation: README claims are not proof for camellia's Android 13-era India vendor blobs, MT6833 modem and Jio IMS configuration. Current camellia Android 16 tree already pins a device-specific IMS implementation. Do not replace it until APK/API compatibility, signing, RIL binding, modem interaction and Jio VoLTE are built and tested against camellia. Preserve current pinned IMS as baseline.

### E. Android memory and low-RAM tuning references
- Android Developers system memory guide: https://developer.android.com/topic/performance/memory/guide/system-wide-memory
- AOSP system memory budgets: https://source.android.com/docs/core/perf/system-memory-budgets
- AOSP lmkd Android 16 source: https://android.googlesource.com/platform/system/memory/lmkd/
- Value: use measured lmkd, reclaim, zRAM and process memory behavior rather than random “RAM booster” properties.
- Caution: Android 17 memory-budget / ZRAM writeback features are not automatically available on our Android 16 / Linux 4.14 target. Only implement features supported by our actual kernel and framework.
- Plan: capture baseline memory pressure, zRAM, LMK events and app retention on stock and target builds; tune only after measurements.

## Bloatware policy (mandatory)

1. Generate a package manifest from the exact donor system/product/system_ext images and the final target build. Record APK path, package name, version, target SDK, shared UID, signing certificate, privileged permissions, requested permissions, native ABIs, services, receivers, providers, overlays, framework resource references and init/service dependencies.
2. Build a dependency graph using manifests, privapp permission XML, default-permission XML, shared UID declarations, package visibility/queries, role holders, framework resource references, overlay targets, init RC files, service declarations and runtime logs.
3. Classify each package:
   - KEEP_CORE: boot, telephony/IMS, modem/RIL, network, Wi-Fi/Bluetooth, camera/media, sensors, power/thermal, security/crypto, storage, package manager, permissions, SystemUI dependencies, Setup Wizard, essential providers.
   - KEEP_FEATURE: required only for a chosen feature (e.g. Xiaomi control center, launcher, themes, gallery, recorder). Include only if feature is retained.
   - OPTIONAL_USER: user-facing standalone app that can be omitted or installed on demand.
   - REMOVE_CONFIRMED: redundant promotion, trial, duplicate store, analytics/ad component only after tracing dependencies and verifying no core feature relies on it.
   - REVIEW: unclear ownership, references or runtime role; keep by default.
4. Prefer not packaging optional apps in the ROM at build time over deleting them after first boot. Keep a recovery/rollback manifest for any later systemless removal.
5. Do not remove core Xiaomi/MediaTek diagnostic, thermal, SAR/RF exposure, modem, carrier config or connectivity services solely because they look like bloatware.
6. Avoid disabling packages globally based on another device's package list. Package name alone is not proof of equivalence.
7. Measure boot time, idle RAM, background CPU/wakeups, battery drain, storage footprint, camera launch, SIM/IMS, SMS, Jio VoLTE, 5G, Wi-Fi, Bluetooth, GPS and OTA/update behavior before and after any debloat change.
8. Ship a conservative default: no ad/promotional preload apps, no duplicate third-party apps, only selected Xiaomi apps/features, and no removal of required platform services. User-facing optional apps can be provided as separate installable packages where licensing permits.

## New sources / citations for follow-up
- Android IMS API: https://source.android.com/docs/core/connect/ims
- MTK AOSP 16 IMS candidate README: https://github.com/xiaomi-mediatek-devs/android_vendor_mediatek_ims
- OneOS HyperOS package inventory: https://github.com/fahadalijaved/OneOS/blob/main/docs/debloat/hyperos.tsv
- UAD-NG package database: https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation/blob/main/resources/assets/uad_lists.json
- HyperOSP runtime reuse approach: https://github.com/Axiaobo7788/HyperOSP
- Android memory guide: https://developer.android.com/topic/performance/memory/guide/system-wide-memory
- Android memory budgets: https://source.android.com/docs/core/perf/system-memory-budgets

## Status labels
All new findings in this file are research leads or maintainer claims. None of the new IMS candidate, HyperOSP hooks, OneOS debloat labels or generic UAD package decisions have been integrated into the camellia ROM. They require exact-build static analysis and device validation.


## Exact India stock firmware audit result (2026-12-11)

GitHub Actions run: https://github.com/Rvkss/PayloadActions/actions/runs/48760939667
Artifact: `camellia-india-stock-firmware-audit`
Source archive: `camellia_in_global_images_V14.0.6.0.TKSINXM_20230922.0000.00_13.0_in_940393ef3c.tgz`
Verified archive MD5: `940393ef3cb6e722b8953ad14247dc16`

The read-only audit completed successfully:
- 1,277 entries in the camellia proprietary-files list checked against the extracted stock vendor/ODM filesystems.
- 1,266 paths present; 11 entries reported absent by exact path coverage.
- The stock `super.img` logical partition listing includes `product_a`, `system_a`, `system_b`, `system_ext_a`, `vendor_a`, and `mi_ext_a`.
- The archive contains target-specific `boot.img`, `dtbo.img`, `md1img.img`, `lk.img`, `tee.img`, `scp.img`, `sspm.img`, `gz.img`, and other MTK firmware components. These remain hardware-reference assets only and are not donor-port material.

The 11 path-coverage misses are:
- `vendor/etc/audio_param_global/VoWEngineFeature_AudioParam.xml`
- `vendor/etc/audio_param_global/VoWEngineFeature_ParamUnitDesc.xml`
- `vendor/etc/audio_param_global/VoWVoiceCommand_AudioParam.xml`
- `vendor/firmware/soc2_2_ram_bt_1_1_hdr.bin`
- `vendor/firmware/soc2_2_ram_bt_1a_1_hdr.bin`
- `vendor/firmware/soc2_2_ram_mcu_1_1_hdr.bin`
- `vendor/firmware/soc2_2_ram_mcu_1a_1_hdr.bin`
- `vendor/firmware/WIFI_RAM_CODE_soc2_2_1_1.bin`
- `vendor/firmware/WIFI_RAM_CODE_soc2_2_1a_1.bin`
- `vendor/firmware/soc2_2_ram_wifi_1_1_hdr.bin`
- `vendor/firmware/soc2_2_ram_wifi_1a_1_hdr.bin`

Interpretation: this is a path-presence audit, not a content-equivalence or bootability test. The missing connectivity entries are especially important because the camellia tree history documents a matched Bluetooth/MCU/Wi-Fi firmware "gold" set. Trace the exact proprietary-files revision and firmware provenance before deciding whether the stock India archive is the right source for these files. Do not silently substitute arbitrary versions; maintain a single matched set and compare SHA-1/SHA-256 against the tree's expected pins. The three audio parameter files also need provenance review before classifying as optional or unnecessary.

The audit's ext4 extraction emitted non-fatal ownership/permission warnings for files under `product/usr/srec`, but the workflow continued, generated the report and uploaded it successfully. Treat file ownership metadata as incomplete for those paths; file path coverage is still useful but not a full filesystem fidelity proof.


## ROM source archive verification (2026-12-11)

Earlier download/extraction workflow run: https://github.com/Rvkss/PayloadActions/actions/runs/48758135211
Artifact: https://github.com/Rvkss/PayloadActions/actions/runs/48758135211/artifacts/16511715794

The workflow verified:
- Target LineageOS 23.2 ZIP SHA-256: `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`; its ZIP contains `payload.bin`.
- HyperOS 3 donor fastboot archive MD5: `d01576a00fce56df137f5bb6e24a164f`; archive is `beryl_in_global_images_OS3.0.303.0.WOQINXM_20261020.0000.00_16.0_in_d01576a00f.tgz`.
- Donor archive inventory contains `super.img`, `boot.img`, `vendor_boot.img`, `dtbo.img`, `md1img.img`, `tee.img`, `scp.img`, `sspm.img`, `lk.img`, and other board-specific images. These are inventory observations only; all donor board-specific images remain prohibited for camellia flashing/transplant.
- This earlier workflow extracted the source archives and generated a file inventory; it did not yet extract the target payload partitions or donor super logical filesystems.

Enhanced deep extraction run: https://github.com/Rvkss/PayloadActions/actions/runs/48761314063
At the latest poll, the target ZIP download and tool installation had succeeded, while the HyperOS donor download was still running. The subsequent payload/super extraction, filesystem extraction, component inventory and compatibility comparison steps had not started. Do not claim that the ROM filesystems or APKs have been extracted until this run completes and artifacts are inspected.
