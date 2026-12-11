# Upstream GitHub Repository Research

Date: 2026-12-11
Target: Xiaomi Redmi Note 10T 5G India (camellia, M2103K19I), MT6833, 4 GB RAM.
Goal: Android 16 base with selectively integrated HyperOS 3 userspace/features while retaining the target device's hardware stack.

This is a candidate index, not an approval to copy or flash code. Every candidate must be pinned to a commit, licensed, diffed against our target tree, and validated on the correct hardware/software interface.

## High-value target-device sources

### 1. fieldmar/android_device_xiaomi_camellia
- URL: https://github.com/fieldmar/android_device_xiaomi_camellia
- Branch: `camellian-23.2`
- Value: newer camellia Android 16 tree fork; explicitly lists M2103K19I among the five model variants; documents per-panel/per-touch-controller boot-time selection, proprietary blob extraction, IMS and connectivity firmware.
- Important limitation: the README says this fork was tested on M2103K19G, while cristidclxvi's base was tested on M2103K19C. M2103K19I is listed but not proven by those tests.
- Review items: compare commits against cristidclxvi's tree; review ViLTE/IMS change, stock modem files, connectivity firmware pins, and whether changes are appropriate for the Indian SKU before adoption.
- License: Apache-2.0 for the tree; individual prebuilt/vendor assets have separate ownership/licensing notes.

### 2. cristidclxvi/android_device_xiaomi_camellia
- URL: https://github.com/cristidclxvi/android_device_xiaomi_camellia
- Branch: `lineage-23.2`; base device tree for the Android 16 target.
- Value: established Android 16 adaptation, device configuration, patches, kernel/modules/IMS manifest and hardware bring-up.
- Critical: retain the pinned MTK IMS stack; the upstream tree explains that it is required for VoLTE on this platform.

### 3. dm700-devs/device_xiaomi_camellia
- URL: https://github.com/dm700-devs/device_xiaomi_camellia
- Value: historical source of much of the camellia device tree, vendor policy, init scripts, power HAL extension, extraction scaffolding and overlays. Useful for provenance and historical diffs, not automatically newer/better than the Android 16 tree.

### 4. rwxrx-rx/twrp-android-device-xiaomi-camellia
- URL: https://github.com/rwxrx-rx/twrp-android-device-xiaomi-camellia
- Branch: `12.1`
- Value: camellia recovery-as-boot configuration, partition/fstab references and touchscreen wake workaround.
- Critical: this device has no dedicated recovery partition. Never invent one or flash an unverified recovery image. Do not replace the daily boot image just to test recovery touch.

### 5. HIZVOICE/android_device_xiaomi_camellia-AERA
- URL: https://github.com/HIZVOICE/android_device_xiaomi_camellia-AERA
- Branch: `main`; AERA branch noted as `aera-16.0`.
- Value: very recent experimental Android 16 AERA recovery bring-up specifically for camellia/MT6833. README says Novatek and FocalTech touch firmware are included and carries the display-wake watchdog lead from the older camellia recovery work.
- Limitations explicitly reported by its author: FBE/Microtrust TEE decryption unproven; recovery mobile data and Wi-Fi unsupported; GKI-only root manager module catalog disabled because camellia has a 4.14 non-GKI kernel.
- Use as a recovery research candidate only; not as a ROM or kernel donor. Verify source tree and commit before any build.

## HyperOS porting and workflow references

### 6. palazik/HyperOS-Port-Python
- URL: https://github.com/palazik/HyperOS-Port-Python
- Value: substantial automated ROM unpack/patch/repack workflow, preflight checks, snapshots/rollback, diff reports, AVB chain validation, modular configuration, payload/super packaging and tests.
- Major incompatibility warning: its README describes support as theoretically Qualcomm Xiaomi devices with GKI 2.0 / kernel 5.10+, and its verified devices are Qualcomm. camellia is MediaTek MT6833 with a 4.14 non-GKI kernel. Do not run its device assumptions, kernel injection, AVB changes, or output packaging on camellia unchanged.
- Action: inspect reusable generic archive parsing, filesystem extraction, reporting, transaction/snapshot and test patterns only. Port/adapt individual functions after code audit; do not import the project wholesale.

### 7. dtnpz/joyeuse-hyperos3-a16-port
- URL: https://github.com/dtnpz/joyeuse-hyperos3-a16-port
- Value: an experimental HyperOS 3 Android 16 port workspace for a different Xiaomi device. Its README explicitly separates donor userspace from target hardware stack, selectively extracts donor system/system_ext/product, keeps stock target hardware reference, enforces SELinux, and documents filesystem/kernel compatibility.
- Limitation: joyeuse/creek are not camellia/beryl; none of its device images, kernel or vendor stack may be transplanted. Reuse its workflow/guardrail ideas only.

## Donor and target separation policy

- Target Android 16 system base: camellia LineageOS 23.2.
- HyperOS donor candidate: Redmi Note 14 5G India (beryl) HyperOS 3 Android 16.
- India hardware reference: exact stock camellia MIUI 14 V14.0.6.0.TKSINXM.
- Candidate donor material is limited to apps, resources, overlays and framework components after API/ABI/signature/permission/service dependency analysis.
- Never transplant beryl boot, kernel, DTBO, vendor, ODM, vendor_boot, modem, firmware, radio, camera or board-specific HALs into camellia.
- Final ROM must keep SELinux enforcing, preserve the MTK IMS/VoLTE path and pass device-specific hardware validation. No bootloader relock on test-key builds.

## Next review queue

1. Compare fieldmar's camellian-23.2 branch against cristidclxvi's pinned branch and review every changed file relevant to M2103K19I.
2. Inspect the AERA recovery tree source, build workflow and exact commit; treat touch workaround as a hypothesis until matched to the user's panel/controller.
3. Inspect HyperOS-Port-Python modules individually for generic extraction, patching, rollback and packaging code that can be safely adapted.
4. Inspect the joyeuse port's extraction/audit workflows for reusable CI design.
5. Continue donor/target filesystem extraction and build a package-level compatibility matrix before integrating any HyperOS app or framework component.

## Evidence note

Repository README claims are maintainer statements, not independent hardware certification. Repository existence or successful CI does not establish that a ROM boots on M2103K19I. Keep every finding tagged as source-claimed, statically verified, built, or physically tested.
