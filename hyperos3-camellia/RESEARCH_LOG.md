# HyperOS 3 for Redmi Note 10T 5G (camellia) — Research Log

Updated: 2026-12-11

## Goal
Build a flashable HyperOS 3-inspired custom ROM for Redmi Note 10T 5G India (M2103K19I, camellia), using an Android 16 base and retaining camellia-specific kernel, vendor, modem, firmware, HALs, device tree, and proprietary blobs. This is not a cross-device full ROM transplant.

## Research findings

### Device-specific Android 16 foundation
- Public device tree: https://github.com/cristidclxvi/android_device_xiaomi_camellia (branch lineage-23.2).
- The tree explicitly lists M2103K19I as Redmi Note 10T 5G / camellia, but says India SKU has not been tested by its maintainer.
- Published Android 16 status claims boot, telephony, 5G, mobile data, SMS, VoLTE, Wi-Fi, Bluetooth, GPS, FM, cameras, audio, sensors, fingerprint, IR, 90 Hz, touch and hotspot working. These are upstream maintainer claims, not validation on this project's handset.
- The tree's kernel and connectivity modules are separate repositories and must be pinned to known revisions.
- MediaTek IMS is a required dependency for VoLTE on this MTK configuration; upstream manifest pins its source revision.
- Proprietary blobs are not included in the device tree; the upstream build instructions extract them from MIUI 14 V14.0.6.0. Our device's known build is V14.0.6.0.TKSINXM, so exact regional compatibility must be audited rather than assumed.
- Upstream build instructions require applying the tree's patches and use lunch target lineage_camellia-bp4a-userdebug.

### HyperOS donor
- Current workflow was configured for Redmi Note 14 5G / POCO M7 Pro 5G India (beryl), OS3.0.302.0.WOQINXM, Android 16.
- Research found a newer India build: OS3.0.303.0.WOQINXM (Android 16), with a Fastboot package listed as 7.8 GB and a Recovery package listed as 5.9 GB. Before changing the download workflow, obtain the complete checksum and exact official CDN filename/URL; do not accept truncated hashes.
- Donor chipset and device hardware differ from camellia. Do not transplant boot, vendor, odm, product firmware, modem, dtbo, kernel, or hardware HAL partitions from beryl.
- Candidate donor material is limited to framework/apps/resources/configuration only after dependency, SDK, ABI, signature, permission, SELinux, overlay, and service checks.

### Important target-base decision
- Android 16 LineageOS 23.2 is the conservative target because the selected HyperOS donor is Android 16.
- A newer Android 17 LineageOS 24.0 release exists for camellia, but it is a different platform version from this donor. Do not switch bases without a separate Android 17 HyperOS donor and a full compatibility review.

## Required research streams (not limited to the two ROM archives)
1. camellia device tree, kernel, kernel modules, MediaTek IMS, vendor blobs, firmware and installation requirements.
2. Other camellia ROMs and forks (LineageOS, crDroid and earlier community trees) for fixes, regressions, overlays, sepolicy and hardware support.
3. HyperOS 3 donor package metadata and partition layout; extract system/product/system_ext/vendor only for analysis, never blindly transplant hardware partitions.
4. HyperOS 3 APK/framework dependencies, privileged permissions, signatures, shared libraries, VINTF/HAL references, SELinux domains, overlays and boot-time services.
5. Android 16 compatibility, dynamic partitions, AVB/vbmeta, payload/fastboot packaging, recovery installation and rollback/recovery plan.
6. Device-specific validation plan: boot, SIM/network, 5G, Jio VoLTE/IMS, calls/SMS, camera/photo/video, Wi-Fi 2.4/5 GHz/hotspot, Bluetooth audio, GPS, fingerprint, sensors, charging/thermal, idle drain, encryption, OTA and recovery.

## Release gates
- No donor hardware firmware/kernel/vendor/HAL replacement.
- No release build until partition layout and image sizes are validated against camellia.
- No "working" claim for M2103K19I/Jio until tested on that exact phone and SIM.
- Keep original stock firmware, target base, donor archives, checksums and build scripts until final ROM passes validation.
- Produce a reproducible build script, source manifest with pinned revisions, audit reports, flashable ZIP, SHA-256, install/rollback instructions and test report.
