# Compatibility matrix — camellia / HyperOS 3

Last reviewed: 2026-12-11

## Chosen base and why

**Use LineageOS 23.2 / Android 16 (23.2-20261208) as the analysis base.**
The donor is HyperOS 3 / Android 16 (OS3.0.303.0.WOQINXM) for the Indian Redmi Note 14 5G (beryl). Matching Android major versions reduces framework/API distance; it does not make proprietary components cross-device compatible.

A newer LineageOS 24.0 / Android 17 camellia build appeared on 2026-12-10. It is deliberately not selected: it is a first test build, tested on one M2103K19C, and Android 17 does not match the Android 16 donor. Revisit only if the project changes its base and donor together.

## Evidence and limitations

- Device tree covers M2103K19I (Redmi Note 10T 5G India), but the maintainer marks this SKU untested. The maintainer's test handset is M2103K19C.
- The Android 16 tree reports telephony, 5G, VoLTE, cameras and other core functions working on its tested device. This is not proof for M2103K19I or Jio.
- Target firmware prerequisite: MIUI 14 Android 13 V14.0.x. The tree's proprietary blobs are Global-derived from V14.0.6.0.TKSMIXM. The exact India V14.0.6.0.TKSINXM stock archive was audited: all 1,280 source paths resolve, but eight connectivity firmware hashes differ from Global-derived pins. Keep those India bytes; do not substitute Global or Beryl files.
- The beryl donor package is a different device. It is a source for selected apps/resources only, never a source for camellia hardware partitions or vendor stack.

## Component decision matrix

| Component | Initial decision | Reason / required work |
|---|---|---|
| Wallpapers, ringtones, static artwork | Candidate / low risk | Copy only after license, format, density and resource checks. |
| Fonts, icons, themes | Candidate / low risk | Validate font format, overlay target and resource IDs. |
| Launcher APK | Candidate / medium risk | Inspect SDK, signature, framework references, permissions, widgets and Xiaomi dependencies. |
| Settings APK | Candidate / medium-high risk | Requires compatible framework APIs, overlays and privileged permissions; do not replace wholesale. |
| Control Center / SystemUI | High risk / gated | Deep framework, SystemUI plugin, resource overlay and signature coupling. Port only after dependency mapping and isolated build tests. |
| Xiaomi framework jars / services | Blocked pending proof | Cross-device service APIs, binder interfaces, permissions and native dependencies may not match. |
| Camera, audio, radio, IMS, fingerprint HALs | Do not take from donor | Keep camellia device stack and MIUI 14-derived blobs. |
| Kernel, boot, vendor, vendor_boot, odm, modem, dtbo, vbmeta, firmware | Prohibited from donor | Device-specific hardware and boot chain; donor images can brick or disable connectivity. |

## Latest static compatibility evidence (extraction run 82)

- Target/donor Android 16 logical partitions were extracted read-only; donor and target package metadata scans completed with zero APK metadata parse errors.
- Donor framework inventory: 146 JARs; target: 45. 133 donor APKs reference Xiaomi/MIUI-specific types.
- Five user-facing first-wave apps remain review-only: Sound Recorder (9 missing target framework classes), Theme Manager (23), File Explorer (20), Gallery (37), WallpaperOS3 (19). Each requires missing framework APIs/services plus permission, signer/shared-UID, overlay and SELinux review. None is approved for installation.
- Core UI packages have larger gaps: donor Settings references 90 framework classes absent from target JARs; SystemUI 80; HyperOS launcher 53; SystemUI plugin 37; Camera 126; Security Center 97. Duplicate Settings/SystemUI copies in system and system_ext show the same counts and must not be double-counted. These are blocked for direct APK replacement; framework/service compatibility work is prerequisite.
- Native scan includes APK-embedded libraries. It reports 900 donor library records with unresolved target dependencies and 114 machine-mismatch records. APEX, linker namespace, VNDK and symbol-version resolution are still incomplete.
- The Gallery donor APK has unresolved libmialgo_utils.so and libxmi_slow_motion_mein.so dependencies. Differently named files in another donor APK are not interchangeable providers. Camera/AI native dependencies remain device/hardware blocked.
- For the user's 4 GB M2103K19I, a build-specific patch is prepared to switch the device tree from its 6 GB Dalvik profile to AOSP's 4 GB profile. It is not yet applied to a full synced tree or runtime-tested.
- Full Android source build remains blocked by host capacity: the measured Actions runner has 15 GiB RAM and 86 GiB free disk; the project build gate is 64 GiB RAM and 400 GiB free disk.

## Release gates

1. Verify donor MD5 exactly: d01576a00fce56df137f5bb6e24a164f.
2. Verify target ZIP SHA-256 exactly: 01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af.
3. Inventory donor APKs, framework jars, overlays, permissions, native libraries and services without copying anything into the target.
4. Generate dependency maps: package -> shared libraries -> framework APIs -> privileged permissions -> native libraries -> SELinux domains.
5. Build only after each selected component has a compatibility decision and rollback path.
6. Test on a spare/test device before the user's daily phone. Required tests include clean boot, encryption, SIM detection, Jio VoLTE/5G, SMS, calls, mobile data, camera, fingerprint, Wi-Fi, Bluetooth, GPS, audio, charging, thermal and OTA.
7. No flashable ZIP until all gates and device-specific tests pass.

## Source references

- Device tree and SKU/test status: https://github.com/cristidclxvi/android_device_xiaomi_camellia
- Android 16 release and checksum: https://github.com/cristidclxvi/android_device_xiaomi_camellia/releases
- Install and firmware requirements: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-23.2/docs/INSTALL.md
- Android 16 device implementation notes: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-23.2/docs/NOTES.md
- Official India donor package metadata and checksum: https://xmfirmwareupdater.com/hyperos/beryl/stable/OS3.0.303.0.WOQINXM/
## Newly identified India-SKU build-identity risk (2026-12-11)

Inspection of the pinned upstream lineage-23.2 source found a more specific result:
- `lineage_camellia.mk` has a build-time default `PRODUCT_MODEL := M2103K19C`, but `libinit/init_xiaomi_camellia.cpp` contains an explicit India row: HWC `India` + SKU `camellia` maps to Redmi Note 10T 5G / M2103K19I. The India model identity is therefore implemented at runtime, provided the phone reports those exact boot properties.
- `configs/rsc/camelliain/ro.prop` exists and selects the India RSC name and MediaTek RAT configuration.
- `BuildDesc` and `BuildFingerprint` remain hard-coded to Global V14.0.6.0.TKSMIXM. The libinit source explicitly does not override fingerprint because the build uses one common fingerprint. This remains an unresolved India identity question; do not invent or spoof an India fingerprint.
- BoardConfig's vendor security patch is tied to the MIUI 14.0.6.0 Global-derived blob baseline (2023-09-01). It must describe the actual shipped vendor blobs, not be raised to platform SPL for appearance.
- The India RSC and runtime model mapping are positive, but they do not prove India vendor/odm/mi_ext/modem/firmware equivalence. Eight connectivity firmware hashes were already found to differ between India and Global pins.

**Required before producing a user build:** capture actual M2103K19I boot HWC/SKU and the exact TKSINXM system/vendor fingerprints; compare India-vs-Global vendor, odm, mi_ext, firmware and modem files by hashes and configuration. Do not alter fingerprint, PRODUCT_MODEL or libinit without verified source values and a safe per-SKU strategy. No flash until this is resolved. See `INDIA_IDENTITY_DEEP_REVIEW.md`.


## Recovered execution evidence correction (2026-12-12)

The 4 GB Dalvik profile is no longer merely a prepared patch:
- Exact patch: `patches/0001-camellia-4gb-dalvik-heap.patch`, one-line change in `device.mk` from `phone-xhdpi-6144-dalvik-heap.mk` to `phone-xhdpi-4096-dalvik-heap.mk`.
- Partial source sync/integration run `48826772033` applied this profile in a disposable CI source tree.
- Workbench validation run `48911795912` passed the clean-apply check against the pinned device tree and verified the AOSP 4 GB profile file exists.
- This is not a full Android build and does not establish effective runtime heap values, zRAM/LMKD behavior, app retention, thermal behavior or India SKU boot stability. Do not describe it as device-tested.
