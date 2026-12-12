# HyperOS 3 / Android 16 port audit — camellia

Status: source audit and preparation only. No ROM has been merged or compiled yet.

## Target device

- Device: Redmi Note 10T 5G (India)
- Model: M2103K19I
- Codename/SKU family: camellia
- SoC: MediaTek MT6833 / Dimensity 700
- RAM: 4 GB on the project handset
- Current stock firmware recorded for the handset: MIUI 14 Android 13, V14.0.6.0.TKSINXM

## Android 16 target base

Use the unofficial LineageOS 23.2 camellia tree as the Android 16 bring-up reference, not as a claim that the India SKU has been tested. The upstream device maintainer lists M2103K19I as untested; the tested handset is M2103K19C. Keep this distinction in all release notes and test plans.

Source repositories and branch:
- `cristidclxvi/android_device_xiaomi_camellia` — `lineage-23.2`
- `cristidclxvi/android_kernel_xiaomi_camellia` — `lineage-23.2`
- `cristidclxvi/android_kernel_modules_xiaomi_camellia` — `lineage-23.2`

The device tree's local manifest also requires the MediaTek vendor sepolicy, MediaTek and Xiaomi hardware repositories, a pinned MediaTek IMS repository, and an older clang toolchain for the 4.14 kernel. Apply the device tree's published patches before building.

## Hardware and partition constraints found in BoardConfig.mk

- A/B dynamic partitions: system, system_ext, vendor, product.
- Super partition size: 9,126,805,504 bytes.
- Dynamic partition group size: 9,122,611,200 bytes.
- Boot partition: 67,108,864 bytes.
- DTBO partition: 8,388,608 bytes.
- Kernel: Linux 4.14.357-openela, built from the device kernel source.
- Stock dtbo is a device-specific prebuilt and must not be replaced with a donor dtbo.
- Boot image contains recovery; there is no separate recovery partition.

These values must be cross-checked against the actual handset's partition metadata before packaging or flashing.

## Porting boundary

Keep these device-specific components from the camellia Android 16 base unless a verified device-specific replacement is built:
- kernel, boot image layout, DTB and DTBO;
- vendor and vendor_boot/device firmware, modem/RIL and connectivity modules;
- fstab, init, VINTF, SELinux device policy and partition metadata;
- camera, fingerprint, audio, display, touch and sensor HAL integration.

Treat HyperOS 3 as a donor for framework/UI and selected system applications only. The selected beryl donor uses Dimensity 7025-Ultra, unlike camellia's MT6833 / Dimensity 700; this is a framework/app donor, not a compatible hardware base. Do not transplant another phone's boot, vendor, modem, firmware, dtbo, display/camera overlays, or device configuration wholesale.

## Integration order

1. Inventory the donor's Android version, build fingerprint, SDK, partition list and package/APK signatures.
2. Compare framework and system package dependencies against the Android 16 target.
3. Separate portable system apps/resources from device-bound framework, HAL and vendor components.
4. Integrate one subsystem at a time: framework resources/overlays, Xiaomi services, SystemUI, Settings, launcher, then optional apps.
5. Check package permissions, privapp allowlists, shared UIDs, signatures, sepolicy, VINTF and init services after each integration.
6. Build a flashable test package only after the source merge passes static checks.
7. Test boot, telephony/IMS, Jio VoLTE/5G, Wi-Fi, Bluetooth, camera, fingerprint, audio, display, sensors, encryption and OTA/sideload behavior on the exact M2103K19I handset.

## Completed inspection work and current blockers

The earlier HyperOS integration workbench run completed the read-only ROM inspection stage. The recorded results are:
- LineageOS 23.2 / Android 16 camellia base extracted; approximately 9,082 files inventoried.
- HyperOS 3.1 / Android 16 beryl donor extracted; approximately 6,518 files inventoried.
- Eight logical partitions identified and audited.
- APK/framework comparison, dependency checks, permissions audit, signer digest/signature verification, manifest validation, and extraction audit tooling completed.
- The earlier Actions run passed 26 project checks. Recorded comparison findings included MIUI-specific framework dependencies, 133 vendor API references, 900 missing native dependency references, 114 architecture mismatches, four zero-byte APKs, and 739 non-executable resource entries. These are donor compatibility findings, not a statement that all donor APKs are usable.
- Prior workbench commits recorded in the project history include `e50f3a0` and `176d4ea`; the detailed inspection outputs and later workbench commits must be used as the source of truth before repeating extraction.

The inspection workflows added later on `main` are supplemental reproducibility workflows, not evidence that extraction had never happened. Do not rerun or repeat the completed extraction merely because those newer workflow artifacts have not yet been reviewed.

Remaining work starts after inspection: reconcile the completed partition/APK audit outputs into one compatibility matrix; classify donor components into portable, patch-required, device-bound, and reject; then begin controlled integration of selected framework/resources and apps. No merged ROM has been compiled or validated on the India M2103K19I handset. Full build, boot, telephony/IMS, Jio VoLTE/5G, Wi-Fi, Bluetooth, camera, fingerprint, audio, display, sensors, encryption and OTA/sideload testing remain pending.

The India M2103K19I SKU remains untested upstream; M2103K19C reports do not establish India-device compatibility.
## Safety rule

Do not flash an experimental build on the daily-use phone. First produce and inspect complete artifacts, checksums, partition-size checks, recovery/fastboot restore instructions, and a test matrix. Never relock the bootloader on an unofficial/test-key build.

## Donor archive pin and parallel inspection

The selected donor is the India Recovery OTA for Redmi Note 14 5G / POCO M7 Pro 5G:
- Build: `OS3.0.303.0.WOQINXM`
- Codename: `beryl`
- Android: 16
- Product family reported by the ROM index: HyperOS 3.1
- Archive: `beryl_in_global-ota_full-OS3.0.303.0.WOQINXM-user-16.0-ec2e1f86e6.zip`
- Published MD5: `ec2e1f86e6513e25a040d09e48f88f8f`
- Official Xiaomi CDN URL: `https://bigota.d.miui.com/OS3.0.303.0.WOQINXM/beryl_in_global-ota_full-OS3.0.303.0.WOQINXM-user-16.0-ec2e1f86e6.zip`

The donor inspection workflow is `.github/workflows/inspect-hyperos3-beryl-donor.yml`. It verifies the pinned archive's MD5, checks ZIP integrity, inventories payload partitions, and extracts only `system`, `system_ext`, and `product` for framework/app comparison. It deliberately excludes donor boot, vendor, modem, DTBO and device firmware. The base and donor inspections are separate Actions workflows so they can run independently; actual artifacts must still be downloaded and reviewed before integration.

The donor device uses a different MediaTek platform (Dimensity 7025-Ultra vs camellia MT6833 / Dimensity 700). Therefore matching Android 16 does not make its hardware components interchangeable. The extracted donor images are analysis inputs only, never flash candidates.

The release page also lists a newer Android 17 / LineageOS 24.0 camellia build, but this project remains pinned to the Android 16 LineageOS 23.2 base. Do not resolve the base using a generic latest-release URL.
