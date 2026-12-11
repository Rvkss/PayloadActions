# India SKU build identity and kernel configuration audit

Date: 2026-12-11
Target handset: Redmi Note 10T 5G India, M2103K19I / camellia
Installed stock: MIUI 14 Android 13, V14.0.6.0.TKSINXM

## Confirmed source-tree facts

Pinned Android 16 target tree: cristidclxvi/android_device_xiaomi_camellia, branch `lineage-23.2`.

The product makefile currently sets:
- PRODUCT_DEVICE := camellia
- PRODUCT_MODEL := M2103K19C
- BuildDesc to MIUI Global V14.0.6.0.TKSMIXM
- BuildFingerprint to Redmi/camellia/camellia:13/.../V14.0.6.0.TKSMIXM:user/release-keys

The BoardConfig currently declares:
- TARGET_KERNEL_CONFIG := camellian_gl_defconfig
- VENDOR_SECURITY_PATCH := 2023-09-01, explicitly tied in comments to Global-derived MIUI 14.0.6.0.TKSMIXM blobs.

The device tree's product comments indicate the product list includes multiple camellia-family SKUs and runtime SKU-based selection is used for several hardware variants. This is useful, but it does not prove that the India M2103K19I build identity, kernel config, firmware, or vendor blobs are correct.

## India-stock evidence already collected

Exact India archive:
`camellia_in_global_images_V14.0.6.0.TKSINXM_20230922.0000.00_13.0_in_940393ef3c.tgz`
MD5: `940393ef3cb6e722b8953ad14247dc16`

Read-only proprietary path and pinned-hash audit (workflow run 8):
- 1,277 vendor/product/odm entries checked against the extracted India stock filesystems in the first audit; a later full-list review found 3 additional system/system_ext source entries
- 1,266 present without a source-list SHA-1 pin
- 3 audio parameter XML files were initially absent by exact path but are present under the India-specific `vendor/etc/audio_param/` directory alias.
- 8 present connectivity firmware files differ from Global-derived upstream SHA-1 pins.
- All 8 regional hash differences are MediaTek Bluetooth, MCU and Wi-Fi firmware files.

The pipeline now resolves the three India audio directory aliases and emits a SHA-1-pinned India source manifest. The eight India firmware files are recorded with their actual local hashes; they must not be replaced with Beryl or Global blobs. See `INDIA_STOCK_BLOB_AUDIT_FINDINGS.md`.

## Existing India SKU handling in the Android 16 device tree

A direct review of the pinned `lineage-23.2` source tree found an explicit India variant in `libinit/init_xiaomi_camellia.cpp`:
- `ro.boot.product.hardware.sku=camellia`
- `ro.boot.hwc=India`
- Runtime product identity: Redmi / camellia / Redmi Note 10T 5G / `M2103K19I`

The compile-time `PRODUCT_MODEL=M2103K19C` is therefore only the default; libinit is designed to override it for the India HWC/SKU pair. Do not remove this runtime mapping or hardcode the CN model into an India-specific image. The actual boot properties from the user's device still need confirmation.

The tree also contains `configs/rsc/camelliain/ro.prop`, with India profile name `camelliain`, RAT `N/Lf/Lt/W/G` and default network `32,32,32,32`. The device makefile ships CN, Global and India RSC profiles, but its own comments warn that the presence of these files alone does not prove MediaTek RSC selected the India profile at runtime. The new stock audit therefore also needs to capture the India vendor's RSC properties and boot selection.

## India properties observed in the extracted stock partitions

The latest completed vendor/product property scan recorded:
- Product fingerprint: `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor fingerprint: `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor security patch: `2023-09-01`
- Product mod-device: `camellia_in_global`

This shows the product-side Android 13 identity and a vendor-side Android 12 base in the same stock package. These are distinct partition properties and must not be collapsed into a guessed single fingerprint. The follow-up extraction included system and system_ext build.prop files, but they yielded no additional model/fingerprint properties in the audited keys. The exact bootloader-provided `ro.boot.hwc` and `ro.boot.product.hardware.sku` values still require a runtime read from the handset.

The stock build.prop scan did not expose a selected RSC profile. The completed vendor RSC inventory found `camelliacn`, `camelliagl`, `camelliain` and `default` profiles. The India `camelliain/ro.prop` specifies `N/Lf/Lt/W/G`, MD1 support 22, LTE enabled, C2K disabled, default network `32,32,32,32`, and points both system/vendor RSC paths to `camelliain`. This matches the device-tree India profile. The completed scan had not yet found the corresponding system-side profile; a follow-up now searches system_ext, product, ODM and cust as well. Runtime selection still depends on the bootloader-provided RSC property and must be confirmed on-device.

## Required resolution before an M2103K19I build

1. Extract stock India build properties from system, system_ext, product, vendor, odm and mi_ext; record ro.product.* and ro.build.fingerprint values separately by partition.
2. Compare India and Global stock images by partition and file hash: vendor, odm, mi_ext, firmware/modem and boot-chain assets. Never substitute beryl donor hardware images.
3. Inspect `camellian_gl_defconfig` and available India/CN SKU configs; determine whether the selected config has actual board-specific differences relevant to M2103K19I. Config filename alone is not proof of mismatch.
4. Inspect device-tree SKU detection and runtime panel, touch, fingerprint, camera, NFC and connectivity selection for M2103K19I.
5. Set PRODUCT_MODEL, BuildDesc, fingerprint and OTA asserts from verified India stock and supported SKU policy. Do not invent a fingerprint or spoof a different SKU; evaluate CTS/Play Integrity consequences separately.
6. Set VENDOR_SECURITY_PATCH to the actual security patch level of the vendor blobs shipped in the build, not the Android 16 platform patch level.
7. Build and run static VINTF/SELinux/AVB checks; then validate on an expendable test device before any daily-device flash.

## Current decision

**BLOCKED for user-device flash.** The Android 16 tree remains an analysis base only until the India SKU identity and blob/config differences are resolved. No device-specific identity values have been changed based on guesswork.

## Source files reviewed

- `lineage_camellia.mk`
- `BoardConfig.mk`
- `device.mk`
- `proprietary-files.txt`

## Related project reports

- `COMPATIBILITY_MATRIX.md`
- `EXPANDED_RESEARCH_BLOATWARE_POLICY.md`
- `IMS_RADIO_DEPENDENCY_AUDIT.md`


Coverage note: the initial 1,277/1,277 India path result covered vendor/product/odm only. The complete pinned proprietary list has 1,280 entries, including one `system/` and two `system_ext/` sources. The audit has been expanded to include those partitions; see `INDIA_STOCK_BLOB_AUDIT_FINDINGS.md` for the scope correction and pending rerun result.


## Full proprietary-source audit update (2026-12-11)

The expanded India stock audit has now resolved all 1,280 entries in the pinned proprietary list (100.00% source-path coverage): 1,268 direct unpinned files, 4 regional/extraction-layout aliases and 8 India-specific connectivity firmware hash differences; no missing entries remain. This resolves the earlier pending system/system_ext source-path check, but does not prove runtime compatibility.

## Radio-region runtime check still required

The stock India `camelliain/ro.prop` and device-tree profile agree, but the stock vendor build.prop and target vendor.prop carry CN-style baseline RAT/C2K/default-network values. The device tree says MediaTek RSC selection is driven by `androidboot.rsc`. Confirm `ro.boot.rsc`, `ro.boot.hwc`, `ro.boot.product.hardware.sku` and effective RAT/C2K properties on the actual handset before altering radio defaults. Jio VoLTE/5G remains a device test gate.


## 4 GB RAM profile audit (2026-12-11)

The user's M2103K19I has 4 GB RAM. The current upstream `device.mk` unconditionally inherits `phone-xhdpi-6144-dalvik-heap.mk`, whose AOSP definition is explicitly the 6 GB phone profile (heap start 16 MB, growth limit 256 MB, max heap 512 MB, target utilization 0.5, min-free 8 MB, max-free 32 MB). AOSP also provides a 4 GB `phone-xhdpi-4096-dalvik-heap.mk` profile (8 MB, 192 MB, 512 MB, 0.6, 8 MB, 16 MB respectively).

The same camellia tree's zRAM comments and configuration are separately tuned around approximately 3.6 GiB physical RAM, 100% zRAM capacity and writeback. This is not a reason to alter zRAM blindly. The 6 GB Dalvik include is a build-time mismatch worth resolving for a dedicated 4 GB India build, but the profile should not be changed until the exact India MIUI 14 heap properties and memory-pressure behavior are compared. Prefer a SKU/RAM-specific product override if the device tree must continue supporting 6 GB variants. HyperOS donor services/apps must also pass memory-pressure, app-reload, idle-drain and thermal tests on the 4 GB handset.


## India kernel defconfig comparison (2026-12-11)

The target kernel repository contains `camellian_gl_defconfig`, `camellian_id_defconfig` and `camellian_in_eea_defconfig`. The current device tree selects `camellian_gl_defconfig`. A direct line comparison shows that the India/EEA-named file is the original Xiaomi Android 13-era config, not a ready replacement for the Android 16 branch:
- `camellian_in_eea_defconfig` lacks the Android 16 branch additions `CONFIG_ZRAM_WRITEBACK`, `CONFIG_UNICODE`, `CONFIG_SONY_FF`, `CONFIG_EROFS_FS`, `CONFIG_EROFS_FS_PCPU_KTHREAD`, `CONFIG_EROFS_FS_PCPU_KTHREAD_HIPRI` and `CONFIG_USB_CONFIGFS_NCM`.
- It retains `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE=y` and `CONFIG_MILLET=y`; the current device tree instead ships the stock DTB and does not enable the MIUI-only MILLET feature.
- The notable India/EEA config difference worth reviewing is `CONFIG_MTK_VOW_DUAL_MIC_SUPPORT=y`, which the current GL config does not set. The kernel Kconfig describes this as enabling a two-channel VOW path to the SoundTrigger HAL. This may affect dual-microphone voice-wakeup behavior; it is not a reason to replace the whole Android 16 GL config.

**Decision:** keep the Android-16-maintained GL-derived config for now; do not switch to the stale India/EEA config wholesale. Check the exact India stock VOW/SoundTrigger properties and test voice-wakeup behavior. If the handset's stock configuration requires dual-mic VOW, consider carrying only `CONFIG_MTK_VOW_DUAL_MIC_SUPPORT=y` into the updated config after verifying SCP/DSP compatibility. The ZRAM writeback and Android 16 filesystem/kernel requirements must remain intact.
