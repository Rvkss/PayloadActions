# Camellia India boot, partition and VINTF source audit — 2026-12-12

## Scope and exact source
- Device target: Redmi Note 10T 5G India, M2103K19I, camellia, MT6833, 4GB.
- Android base: LineageOS 23.2 / Android 16.
- Device-tree revision: b66891910372565684035903164a1aadb916cd69.
- This is a source-level audit of the pinned tree, not a live handset partition dump and not a build result.

## Verified boot and partition declarations
From BoardConfig.mk (blob ea6970edf6f37a86d320bb6e0532d00a8026f2f8):
- A/B OTA partitions declared: boot, product, system, system_ext, vbmeta, vbmeta_system, vbmeta_vendor, vendor.
- Dynamic partitions: system, system_ext, vendor, product.
- Super partition size: 9,126,805,504 bytes.
- Dynamic partition group size: 9,122,611,200 bytes.
- Boot partition size: 67,108,864 bytes (64 MiB).
- DTBO partition size: 8,388,608 bytes (8 MiB).
- Flash block size: 131,072 bytes.
- Boot header version 2; Image.gz kernel; DTB included in boot image.
- Device tree declares BOARD_USES_RECOVERY_AS_BOOT := true: recovery is carried in boot.img; there is no separate recovery image/partition in this layout.
- Device tree uses a device-specific prebuilt DTBO; BoardConfig documents stock DTBO MD5 69f38af3796c4b8512eef0aa8910eaeb. Do not replace it with Beryl DTBO.
- Stock boot partition is slot-selected; fstab includes /dev/block/by-name/boot with slotselect and separately references dtbo and odmdtbo.
- Super partition and partition sizes must still be checked against actual M2103K19I handset partition metadata before packaging. No flash action is approved.

## India SKU source mapping
From libinit/init_xiaomi_camellia.cpp (blob 2dae6cb1e041f5c8caecc794ff6580bbb12734b7):
- The source explicitly maps HWC=India + SKU=camellia to Redmi Note 10T 5G / M2103K19I.
- HWC=CN + SKU=camellia maps to Redmi Note 10 5G / M2103K19C.
- This is a source-level mapping, not proof that the target handset reports those exact boot properties at runtime.
- The India mapping requires ro.boot.hwc=India as well as ro.boot.product.hardware.sku=camellia. If HWC is absent, the catch-all may resolve to M2103K19C. The user's earlier known property snapshot did not establish ro.boot.hwc; run the read-only identity capture before any India product identity change.
- The libinit code intentionally does not set build fingerprint. Do not use it to mask an incorrect regional fingerprint.

## Product identity mismatch still open
From lineage_camellia.mk (blob f74fb3a93350492598c43ce30efb4ee4b667b8c8):
- Default PRODUCT_MODEL is M2103K19C.
- PRODUCT_BUILD_PROP_OVERRIDES use Global TKSMIXM build description/fingerprint.
- The target user's stock baseline is India V14.0.6.0.TKSINXM. Earlier stock audit records separate product and vendor fingerprint values; do not collapse these into one fingerprint.
- Candidate India product-identity patch remains un-applied until exact handset properties and generated Android 16 partition build.prop sources are checked. Do not invent or spoof values.

## VINTF / kernel / vendor boundary
From manifest.xml (blob 460d93e576e42b4c7070323a26007dfacbb00431):
- Device manifest declares target-level 6.
- It declares HIDL audio, camera provider, graphics, keymaster, dual-slot radio and IMS radio instances, fingerprint and MediaTek vendor HALs.
- RIL/IMS instance declarations are source declarations only; they do not prove that all services register at runtime or that Jio VoLTE/5G works.

From BoardConfig.mk and lineage_camellia.mk:
- Kernel source is Linux 4.14.357-openela, with camellian_gl_defconfig provisionally selected.
- Product disables PRODUCT_OTA_ENFORCE_VINTF_KERNEL_REQUIREMENTS because Android 16 kernel FCM 6 requirements exceed the 4.14 config surface. This is an explicit compatibility risk, not a clean VINTF pass.
- Vendor baseline is Android 12 / VNDK 31; device product declares PRODUCT_EXTRA_VNDK_VERSIONS := 31. Keep the exact India MIUI 14 vendor/modem/firmware; do not transplant Beryl vendor, kernel, boot chain, firmware, HAL or camera/display binaries.
- BoardConfig uses AVB with test keys and hashtree-disabled flag for custom builds. Keep bootloader unlocked; never relock on test-key builds.

## Source assertions performed in this continuation
A scripted source-content assertion checked 14 facts and all passed:
1. 64 MiB boot size
2. 8 MiB DTBO size
3. 9,126,805,504-byte super size
4. 9,122,611,200-byte dynamic group
5. recovery-as-boot declaration
6. no dedicated recovery entry in the fstab
7. slot-selected boot fstab entry
8. system/system_ext/vendor/product dynamic partition list
9. VINTF target-level 6
10. both IMS radio slot instances
11. exact India HWC+SKU libinit mapping
12. product default still M2103K19C
13. OTA kernel requirement enforcement disabled
14. 4.14 kernel source/config declaration

This assertion was run against the exact pinned GitHub source files and their blob SHAs listed above. It is not equivalent to running check_vintf, parsing the live GPT, compiling boot images or booting the phone.

## Release blockers and next steps
1. Read the target handset's ro.boot.hwc and ro.boot.product.hardware.sku with the read-only capture helper; confirm India HWC and camellia SKU before choosing product identity.
2. Obtain actual M2103K19I GPT/by-name partition metadata and compare boot, dtbo, super, dynamic group and slot topology with these source declarations.
3. Verify exact stock India DTBO and boot/recovery restore path. Recovery is integrated in boot; no recovery partition should be assumed.
4. Run check_vintf against the generated target images and exact stock vendor; document every FCM/kernel/vendor mismatch. Do not treat disabled OTA kernel enforcement as a pass.
5. Verify all manifest HAL instances against generated init services, VINTF fragments, vendor blobs and runtime service registration.
6. Complete India IMS/IPsec linker, SELinux, init and Jio test closure on a spare M2103K19I.
7. No daily-phone flash until all build, AVB, recovery, partition, India SKU and runtime gates pass.
