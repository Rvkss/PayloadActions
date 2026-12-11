# HyperOS 3 camellia port — current integration status

Updated: 2026-12-11

## Target and donor

- Target base: unofficial LineageOS 23.2 / Android 16 for camellia.
- HyperOS donor: Redmi Note 14 5G / beryl, HyperOS 3 Android 16, OS3.0.303.0.WOQINXM.
- Target and donor logical partitions have been extracted read-only in completed workflow run 61.
- Donor hardware stack is not portable: Beryl is MT6855 / kernel 6.12 / PowerVR; camellia is MT6833 / kernel 4.14 / Mali-G57 MC2.
- Preserve camellia kernel, vendor, ODM, modem, firmware, DTBO, boot chain and hardware HALs. Never transplant Beryl hardware partitions.

## India stock source

- Exact source: MIUI 14 V14.0.6.0.TKSINXM fastboot archive.
- Archive MD5 verified: `940393ef3cb6e722b8953ad14247dc16`.
- Proprietary source-list entries checked: 1,277.
- India source-path coverage: 100% (1,277/1,277).
- The three audio parameter regional aliases resolve to files under `vendor/etc/audio_param/`.
- Eight MediaTek Bluetooth/MCU/Wi-Fi firmware files differ from Global-derived upstream SHA-1 pins. The exact India bytes and SHA-1 values are recorded in the regional manifest; do not replace them with Global or Beryl files.
- India source manifest: `india-regional-blob-source-manifest.json` in the India stock audit artifact.
- Stock vendor RSC profile `camelliain/ro.prop` exists and specifies `N/Lf/Lt/W/G`, MD1 support 22, LTE enabled, C2K disabled and default network `32,32,32,32`. Runtime RSC selection is not yet verified.

## India SKU

The LineageOS camellia device tree has a runtime libinit row for:
- `ro.boot.hwc=India`
- `ro.boot.product.hardware.sku=camellia`
- Model `M2103K19I` / Redmi Note 10T 5G.

The actual boot properties on the user's handset still need runtime confirmation. The vendor fingerprint is Android 12 / SPL 2023-09-01 while product fingerprint is Android 13; preserve this partition distinction.

## HyperOS app/framework compatibility

Completed run 61 static DEX scan:
- Target framework JARs: 45; donor framework JARs: 116.
- Target framework class definitions: 61,039; donor: 94,786.
- 119 donor APKs reference Xiaomi/MIUI-specific types.
- Five donor-only user-facing apps were put into first-wave static review: Theme Manager, Wallpaper, Gallery, File Manager, Sound Recorder.
- All five show missing MIUI framework classes in the target. Examples: Theme Manager 23 missing classes, Wallpaper 19, Gallery 39, File Manager 29, Sound Recorder 9.
- SystemUI, telephony, camera, Settings, Security Center and launcher have substantially larger API gaps and remain blocked.
- No donor APK or framework JAR is approved for direct copying.

A provider-JAR mapping pass is being added to show which donor framework JAR supplies each missing class. It remains static evidence, not runtime compatibility proof.

## Tooling and build status

- 26 automated Python audit tests passed in run 116.
- Binary AndroidManifest parsing, native ABI inventory, India regional blob aliases, release-gate tests and DEX class parsing are covered.
- GitHub-hosted runner measured 4 vCPU, 15 GiB RAM and about 87 GiB free disk. This is below the project's conservative minimum for a clean Android 16 full source build (32 GiB RAM / 120 GiB free disk).
- Full Android source sync/compile has therefore not been started on this runner. This is an environment-capacity limitation, not a completed build.
- No framework merge, flashable ZIP, or device runtime test has been completed.
- Automatic donor copy remains disabled; flashable release gate remains BLOCKED.

## Next work

1. Complete provider-JAR mapping and binary-manifest fallback scan.
2. Inspect missing class providers, MIUI framework API compatibility, signatures/shared UID, native ABI and privapp/overlay requirements.
3. Verify India SKU boot properties, system/vendor RSC selection, VINTF, IMS and Jio VoLTE/5G.
4. Obtain a build environment meeting the measured source-build requirements.
5. Only then stage a minimal, reviewable app/framework integration and build/test on M2103K19I.
