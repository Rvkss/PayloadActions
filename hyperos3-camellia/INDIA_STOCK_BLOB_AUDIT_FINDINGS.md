# India MIUI 14 blob audit — measured result

Date: 2026-12-11
Device target: Redmi Note 10T 5G India, M2103K19I / camellia
Source firmware: V14.0.6.0.TKSINXM
Workflow run: https://github.com/Rvkss/PayloadActions/actions/runs/48779107205
Artifact: camellia-india-stock-firmware-audit (run 8)

## Verified source

The exact India fastboot archive was downloaded and MD5-verified:
`camellia_in_global_images_V14.0.6.0.TKSINXM_20230922.0000.00_13.0_in_940393ef3c.tgz`
MD5: `940393ef3cb6e722b8953ad14247dc16`

The vendor, ODM and product filesystems were inspected read-only. The proprietary-files list pinned from the camellia Android 16 device tree was compared against the extracted files. No proprietary binaries were uploaded to the artifact.

## Measured coverage

| Result | Count |
|---|---:|
| Proprietary-list entries checked | 1,277 |
| Present, no expected SHA-1 pin in source list | 1,266 |
| Missing exact path | 3 |
| Present but SHA-1 differs from upstream pin | 8 |

The three missing entries are:
- `vendor/etc/audio_param_global/VoWEngineFeature_AudioParam.xml`
- `vendor/etc/audio_param_global/VoWEngineFeature_ParamUnitDesc.xml`
- `vendor/etc/audio_param_global/VoWVoiceCommand_AudioParam.xml`

The eight SHA-1 mismatches are all in the MediaTek connectivity firmware group:
- Bluetooth: `soc2_2_ram_bt_1_1_hdr.bin`, `soc2_2_ram_bt_1a_1_hdr.bin`
- MCU: `soc2_2_ram_mcu_1_1_hdr.bin`, `soc2_2_ram_mcu_1a_1_hdr.bin`
- Wi-Fi: `WIFI_RAM_CODE_soc2_2_1_1.bin`, `WIFI_RAM_CODE_soc2_2_1a_1.bin`, `soc2_2_ram_wifi_1_1_hdr.bin`, `soc2_2_ram_wifi_1a_1_hdr.bin`

The artifact `blob-coverage.json` records the expected and actual SHA-1 for each mismatch.

## Interpretation

This is strong evidence that the upstream proprietary-list SHA-1 pins are not an exact byte match for all firmware in the user's India build. It does **not** by itself prove the eight files are unusable: the pinned list is from the community device tree and may represent another regional stock build. The three audio XML paths may be absent, renamed or sourced differently in this India build; their absence must be resolved rather than silently ignored.

Do not replace these eight India firmware files with donor Beryl files. Do not blindly overwrite the India files with Global-pinned versions. Preserve the exact verified India firmware blobs and investigate the device-tree source-list revision, SKU selection and runtime consumers.

## Required next actions

1. Diff the upstream Global-derived proprietary list against the India stock paths and identify whether the three audio XML files have renamed equivalents.
2. Record exact India SHA-1 values for the eight differing connectivity firmware files and retain them as India-source inputs.
3. Check init scripts, firmware loader configuration and vendor manifest references to determine which firmware variants are selected at runtime.
4. Update the camellia extraction/build configuration to use the user's verified India stock source, not a guessed Global source.
5. Keep Jio VoLTE/5G, Wi-Fi, Bluetooth, audio and camera device tests as release gates.

## Decision

**India source is now measured, but the M2103K19I release gate remains BLOCKED.** Path-only presence is not proof of functionality, the 3 missing entries are unresolved, and the 8 hash differences require regional source reconciliation. No flashable ROM is authorized by this audit.
