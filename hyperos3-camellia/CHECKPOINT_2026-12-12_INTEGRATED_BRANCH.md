# HyperOS 3 camellia — integrated branch checkpoint

Checkpoint commit base: `d1a0d2e455049308839d70d940b47151458dfc56`
Active branch: `hyperos3-camellia-integrated`
Parent/base: `hyperos3-camellia-port` at `ea1ec5c939c0f2f5e3bbf6b39342b050b52a6eed`
Git compare: integrated branch is **49 commits ahead, 0 behind** the port branch; merge base is exactly the port head. No merge, rebase, force update or deletion was performed.

## Device and immutable safety boundary

- Redmi Note 10T 5G India, `M2103K19I`, `camellia`, MT6833, 4 GB RAM.
- Owner-captured stock: MIUI 14 Android 13 `V14.0.6.0.TKSINXM`; HWC `India`, SKU `camellia`, boot RSC `camelliain`.
- Android 16 target base: LineageOS 23.2. Donor: Redmi Note 14 5G India `beryl`, HyperOS 3 Android 16 `OS3.0.303.0.WOQINXM`.
- Beryl remains app/resource donor only. Never import its boot, vendor, odm, modem, firmware, dtbo, vbmeta, kernel or hardware HALs.
- Do not flash the daily handset. No flashable ZIP is produced or authorized.

## Consolidated source integration now present

- Pinned local manifest includes the camellia device/kernel/IMS/sepolicy projects plus six exact shared patch project revisions.
- `tools/camellia-integration.sh` provides guarded preflight, full-source sync, integration and India build gates.
- `0001-camellia-4gb-dalvik-heap.patch` selects the AOSP 4 GB Dalvik profile.
- `0002-camellia-india-product-identity.patch` adds `lineage_camellia_in-bp4a-userdebug`, model `M2103K19I`, preserves `ro.product.mod_device=camellia_in_global`, removes inherited Global/C Android 13 BuildDesc/Fingerprint literals, and retains the owner-captured India vendor fingerprint:
  `Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`.
  Android 16 system/product fingerprint generation is intentionally left to the build system; generated partition build.prop is not yet available or verified.
- `0003-camellia-india-extraction-switch.patch` makes the India list opt-in via `CAMELLIA_INDIA_BLOBS=1`; without that flag, the original Global list remains the default.
- `proprietary-files-india.txt` is a manual-only 1,280-entry transformation of the pinned source list: eight India-specific MTK connectivity firmware SHA1 overrides and three audio-param source-to-destination remaps. Its audit flag `automatic_copy_allowed=false` is retained.
- `tools/validate-camellia-india-proprietary-list.py` verifies exact source-list transformation and 1,280 entries. It passed in the latest device-patch validation.
- `tools/verify-camellia-india-connectivity-firmware.py` checks 11 regional files (eight firmware plus three audio-param files). It has not been run against extracted blobs because extraction has not been performed. The build script hard-blocks until all 11 hashes pass.
- Read-only India identity/radio capture helpers are present; they do not request serial, IMEI, IMSI, ICCID or user files.

## CI evidence — use these IDs; do not repeat successful work

- **Workbench validation SUCCESS:** run `48940288735` on commit `d1a0d2e455049308839d70d940b47151458dfc56`. Static validation, exact device patch application (4 GB profile + India product target + extraction selector), India list validation, and all pinned source revision checks passed.
- **Integration bundle checks SUCCESS:** run `48940288682` on the same commit. Shell/Python syntax, manifest, 4 GB/India gates and read-only capture-helper checks passed.
- **India blob manifest preflight SUCCESS:** run `48939549531`. It verified the 1,280-entry constrained list and exact-source extraction selector patch.
- **Shared patch audit SUCCESS:** run `48939152472`. All ten candidate patches passed apply-check against exact pinned project revisions. Six are selected for integration; four remain deferred for behavioral review.
- **Patch audit artifacts:**
  - `16601308539` Bluetooth candidate patch review
  - `16601905432` Wi-Fi candidate patch review
  - `16601438034` Codec2 patch review
  - `16601532424` FMRadio patch review
  - `16602245227` Sensors patch review
  - `16600549940` LiveDisplay deferred patch review
- **Latest partial Android 16 source sync:** run `48940288646` is still in progress at the selected device/shared-project sync step. Use this latest run/artifact when it finishes. Earlier overlapping partial-sync runs were triggered by intermediate commits; do not launch another sync while the latest run is active. Partial sync covers selected projects only, not a full Android source checkout or ROM build.
- Earlier intermediate failures are superseded by the successful latest static/device validation; do not repeat them.

## Patch selection

Selected for integration:
1. Bluetooth A2DP reconnect after profile drop.
2. Wi-Fi country-code chip fallback.
3. Wi-Fi SoftAP share STA channel.
4. Codec2 MTK dequeue-fence leak.
5. FMRadio RDS LP64 struct.
6. Sensors multihal vendor type.

Deferred (apply-check passes are not behavioral approval):
- Bluetooth MTK sniff subrating.
- Bluetooth MTK stray command response.
- Wi-Fi MTK configurechip quirk.
- LiveDisplay sysfs SE-value parameterization.

## Explicitly not done

- No India proprietary blob extraction; no binaries copied by this session.
- No full Android 16 source sync, full ROM compile, flashable ZIP, flash or device runtime test.
- No generated `system/product/vendor/odm/build.prop` inspection.
- No runtime Jio IMS/VoLTE/5G, camera, audio, sensors, Wi-Fi/BT, thermal, encryption, recovery or OTA test.
- SystemUI/Settings source review is already closed successfully (run `48936973895`, artifact `16601172836`); no donor APK/JAR/RRO was copied. RRO compile/idmap/runtime checks remain open.
- India stock firmware audit is already complete (run `48924247964`, artifact `16595500893`); do not repeat it.
- Android 16 target/donor extraction inventory is already complete (run `48920964488`, artifact `16593696211`); do not repeat it.
- Current hosted Actions runner measured about 15 GiB RAM / 87 GiB free disk, below the guarded full-build requirement of 64 GiB RAM / 400 GiB free disk. No qualified full-build host has been provisioned.

## Exact next step

1. Let run `48940288646` finish; inspect its artifact for the selected six patches, 4 GB profile and India product/extraction patches. Use only that latest successful artifact.
2. On a qualified x86_64 build host, sync the full pinned Android 16 tree. Manually select the exact India `TKSINXM` stock source and run:
   `CAMELLIA_INDIA_BLOBS=1 python3 device/xiaomi/camellia/extract-files.py /absolute/path/to/extracted/TKSINXM --extract-factory`.
   This command has **not** been run in this session.
3. Run the 1,280-entry validator and 11-file India hash verifier; then build `lineage_camellia_in-bp4a-userdebug`.
4. Inspect generated system/product/vendor/odm build properties, VINTF, AVB, SELinux, init and partition layout. Runtime-test on an expendable exact M2103K19I before considering any daily-device flash.

Status: reproducible source-integration branch assembled and static/device-patch validated; partial source sync still running; India blob extraction and full ROM build remain blocked/pending.
