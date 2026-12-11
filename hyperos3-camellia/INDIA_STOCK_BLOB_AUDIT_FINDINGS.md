# India MIUI 14 blob audit — measured regional result

Date: 2026-12-11
Device target: Redmi Note 10T 5G India, M2103K19I / camellia
Source firmware: V14.0.6.0.TKSINXM
Evidence: workflow run 10 and extracted report artifacts.

## Verified source

The exact India fastboot archive was downloaded and MD5-verified:
`camellia_in_global_images_V14.0.6.0.TKSINXM_20230922.0000.00_13.0_in_940393ef3c.tgz`
MD5: `940393ef3cb6e722b8953ad14247dc16`

The vendor, ODM and product filesystems were inspected read-only. No proprietary binaries were uploaded.

## Regional path and hash findings

The original comparison found 1,277 entries in the upstream camellia proprietary list:
- 1,266 exact-path files were present without an upstream SHA-1 pin.
- 8 firmware files were present but did not match Global-derived upstream SHA-1 pins.
- 3 audio XML files were initially reported missing by exact path.

The follow-up search of the extracted India vendor filesystem found all three audio XML files under `vendor/etc/audio_param/`, rather than the upstream list's `vendor/etc/audio_param_global/`:
- `VoWEngineFeature_AudioParam.xml`
- `VoWEngineFeature_ParamUnitDesc.xml`
- `VoWVoiceCommand_AudioParam.xml`

These are regional directory aliases, not absent files. The updated audit measured 100.0% India source-path coverage: all 1,277 entries resolve, including these 3 regional aliases. It emits a SHA-1-pinned India source manifest with 1,277 entries, recording the exact resolved India path, file size and SHA-1. It does not copy or publish proprietary binaries.

The eight upstream-pin differences are all MediaTek connectivity firmware:
- Bluetooth: `soc2_2_ram_bt_1_1_hdr.bin`, `soc2_2_ram_bt_1a_1_hdr.bin`
- MCU: `soc2_2_ram_mcu_1_1_hdr.bin`, `soc2_2_ram_mcu_1a_1_hdr.bin`
- Wi-Fi: `WIFI_RAM_CODE_soc2_2_1_1.bin`, `WIFI_RAM_CODE_soc2_2_1a_1.bin`, `soc2_2_ram_wifi_1_1_hdr.bin`, `soc2_2_ram_wifi_1a_1_hdr.bin`

The differing India files exist and their actual India SHA-1 values are recorded in `india-regional-blob-source-manifest.json`. The upstream pins are from a Global-derived source list; their mismatch does not mean the India firmware files are corrupt. It means the build must use the India files and must not substitute Beryl or blindly use Global versions.

## India radio-region profile evidence

The India stock artifact also contains `vendor/etc/rsc/camelliain/ro.prop`:
- RAT profile: `N/Lf/Lt/W/G`
- MD1 support: `22`
- LTE support: enabled
- C2K support: disabled
- Default network: `32,32,32,32`
- RSC name: `camelliain`

The stock package also carries CN, Global and default RSC profiles. The India `camelliain` profile matches the corresponding profile already present in the camellia device tree. This proves the India profile file is available in the vendor image, not that the bootloader selected it at runtime. The referenced system RSC path and boot-time RSC selector still require confirmation.

## Interpretation and next steps

1. Use the India-specific manifest as the source-of-truth for blob extraction from the verified `V14.0.6.0.TKSINXM` archive.
2. Apply the three explicit audio path aliases when resolving source-list entries.
3. Keep the eight connectivity firmware files from India stock; inspect their init/config consumers and validate Wi-Fi/Bluetooth on the device.
4. Check IMS, modem and Jio VoLTE/5G against the India vendor stack. This audit alone does not validate radio behavior.
5. Resolve remaining India SKU build identity, kernel config, VINTF, SELinux and runtime test evidence before flash.

## Decision

**India source path coverage is now measured at 100% (1,277/1,277), but device release remains BLOCKED.** The source manifest pins local India bytes; it is not proof of runtime compatibility, Jio IMS operation or bootability. No flashable ROM is authorized by this audit.


## Coverage scope correction (2026-12-11)

A follow-up review of the complete `device-tree-proprietary-files.txt` found 1,280 non-comment source entries, not 1,277. The first regional audit covered 1,277 entries under vendor/product/odm, but the list also contains three source entries outside those roots:
- `system/lib64/libstagefright_bufferqueue_helper.so` (renamed into vendor at build time)
- `system_ext/etc/permissions/com.android.hotwordenrollment.common.util.xml`
- `system_ext/framework/com.android.hotwordenrollment.common.util.jar`

The earlier 100.0% figure is therefore **100% of the 1,277 audited vendor/product/odm entries**, not yet 100% of the full proprietary list. The comparison tool and India stock workflow have now been expanded to inspect `system` and `system_ext` as well, preferring the complete slot-A logical image for reproducible source auditing. A fresh run must verify these three entries before full-list coverage can be claimed. Until then, India blob source coverage is complete for the original 1,277-entry subset and pending for the remaining three entries.


## Full 1,280-entry audit result (2026-12-11)

The expanded workflow now completed successfully against the exact India archive and all source partitions. The full pinned list resolves **1,280/1,280 entries (100.00%)**:
- 1,268 present at the listed path without an upstream SHA-1 pin.
- 4 present through an explicit regional/extraction-layout alias.
- 8 present with India SHA-1 values that differ from Global-derived upstream pins.
- 0 missing, 0 read errors, 0 unextracted partitions.

The four aliases comprise the three India audio XML files under `vendor/etc/audio_param/` and the system-as-root source `system/lib64/libstagefright_bufferqueue_helper.so`, found at `filesystem/system/system/lib64/libstagefright_bufferqueue_helper.so`. The two `system_ext/` sources resolve at their direct partition paths. The comparison tool now understands this system-as-root layout and has a regression test for it.

This is **source-path coverage**, not runtime approval. The eight India connectivity firmware hash differences remain pinned to their exact India bytes. No proprietary binary was uploaded or copied into the ROM.

## RSC selection remains a separate radio gate

The India stock vendor filesystem contains CN, Global, India and default RSC profile files. Its `camelliain/ro.prop` specifies RAT `N/Lf/Lt/W/G`, C2K disabled, MD1 support 22 and default network `32,32,32,32`. The device-tree India profile matches these values.

However, the stock vendor `build.prop` and current target `vendor.prop` also contain CN-style baseline RAT/C2K/default-network properties. The device tree documents that MediaTek RSC selects a profile from `androidboot.rsc` (`ro.boot.rsc` at runtime); merely shipping `camelliain/ro.prop` does not prove it is selected. Do not rewrite the baseline radio properties based on the profile file alone. Confirm the actual handset's `ro.boot.rsc`, HWC/SKU and effective post-boot RAT/C2K properties, then test Jio IMS/VoLTE/5G before deciding any change.


## India Wi-Fi/Bluetooth firmware hash overrides (2026-12-11)

The complete audit found eight vendor firmware blobs whose bytes in the exact India stock archive differ from the Global-derived SHA-1 pins in upstream `proprietary-files.txt`. Their verified India SHA-1 values are recorded in `india-firmware-sha1-overrides.txt` as a reviewable override manifest. It is not a binary patch and does not modify the upstream device tree automatically. For an India-specific build, replace only the matching eight hash values after the `|` in the corresponding `vendor/firmware/` entries; retain the same paths and destination mapping.

These are the BT RAM headers, MCU RAM headers, and Wi-Fi RAM code/header files listed in that manifest. They are regional firmware payloads, so use the exact India bytes and do not substitute Beryl donor files or Global hashes. The override manifest records source-file hashes only; runtime compatibility still requires Wi-Fi, Bluetooth, suspend/resume, hotspot and coexistence tests on M2103K19I.

## RSC profile contents from the stock India image

The full filesystem audit found four RSC profile directories: `camelliacn`, `camelliagl`, `camelliain`, and `default`. The India and Global `ro.prop` files currently have matching values: RAT `N/Lf/Lt/W/G`, MD1 support 22, C2K support 0, and default network `32,32,32,32`. The China profile differs (includes C2K and has a different default-network value). No RSC-related init/property reference was found by the stock text scan, so the actual selected profile on a running India handset is still not proven. Check runtime `ro.boot.rsc`, HWC/SKU and effective radio properties before changing any defaults.
