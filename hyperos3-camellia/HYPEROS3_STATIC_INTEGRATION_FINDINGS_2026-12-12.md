# HyperOS 3 static integration findings — 2026-12-12

This report is derived from the recovered GitHub Actions run 87 artifact `camellia-rom-extraction-inventory` (2,162,059-byte ZIP; inventory JSON only, no partition images). It is static analysis, not runtime compatibility proof.

## Verified aggregate findings

| Check | Result | Meaning |
|---|---:|---|
| Target APKs scanned | 159 | Static metadata and signer scan completed |
| Donor APKs scanned | 354 | Static metadata and signer scan completed |
| Matched package variants | 43 | Same package/variant found in both inventories |
| Certificate matches | 0 / 43 | No matched pair has a verified matching signer digest |
| Target framework JARs | 45 | Target framework inventory |
| Donor framework JARs | 146 | Donor framework inventory |
| Donor APKs referencing Xiaomi/MIUI types | 133 | Vendor API coupling exists |
| Donor partition + APK native records | 2,800 | Includes 1,908 partition and 892 APK-embedded records |
| Donor native records with unresolved target dependency names | 900 | Static DT_NEEDED name comparison only |
| Donor native machine mismatches | 114 | Do not transplant these binaries |
| APKs in permission audit | 354 | 8,306 permission requests scanned |
| Requests not defined by target permission inventory | 5,782 | Static definition gap; not all are necessarily runtime-required |

Both signer inventories completed. The 43 matched package variants have zero certificate matches and are marked mismatched or unverified. This is a hard blocker for simply replacing same-name target packages; package name equality does not establish update compatibility or shared UID compatibility.

## First-wave app dependency matrix

| App | Missing target framework classes | Key provider/API family | Disposition |
|---|---:|---|---|
| Sound Recorder (`com.android.soundrecorder`) | 9 | `miui-framework.jar`: MiuiAudioPlaybackRecorder, FeatureParser, backup/account APIs | Review only |
| Theme Manager (`com.android.thememanager`) | 23 | `miui-framework.jar`: ThemeResources, ThemeNativeUtils, IconCustomizer, DRM and preloaded-app APIs | Blocked |
| File Explorer (`com.mi.android.globalFileexplorer`) | 20 | `miui-framework.jar`: MirrorManager, ThemeResources, account/telephony APIs | Blocked |
| Gallery (`com.miui.gallery`) | 37 | `miui-framework.jar`: MiShare Binder interfaces, mirror APIs, backup/account APIs | Blocked |
| WallpaperOS3 (`com.miui.miwallpaper`) | 19 | `miui-framework.jar` / `miuix.jar`: MiMotion Binder interfaces, theme and backup APIs | Blocked |

These missing classes are referenced by donor DEX files but are absent from the target framework-JAR set. The class provider map points mainly to donor `miui-framework.jar` and, for MiMotion APIs, `miuix.jar`. Importing those JARs alone would not provide the required Binder services, permissions, SELinux policy, service registration, or native providers.

## Native and hardware safety

The donor Beryl hardware platform is not compatible with camellia: Beryl is MT6855 / kernel 6.12 / PowerVR; camellia is MT6833 / kernel 4.14 / Mali-G57 MC2. Keep camellia boot chain, kernel, vendor, ODM, modem, firmware, camera and hardware HALs. The donor native dependency report is a blocklist/triage aid only; unresolved names and ELF machine mismatches prohibit batch copying.

## India SKU and firmware

- User-confirmed stock build: `V14.0.6.0.TKSINXM`, model `M2103K19I`.
- Device-tree runtime libinit contains a row for `ro.boot.hwc=India` and `ro.boot.product.hardware.sku=camellia`, setting model `M2103K19I`.
- India RSC file `configs/rsc/camelliain/ro.prop` exists.
- The upstream shared product makefile still carries a Global fingerprint. Do not change it until the live handset's selected HWC/SKU/RSC and product/vendor fingerprints are captured and checked against the India stock image.
- Read-only capture helper: `tools/capture-camellia-india-identity.sh`. It reads selected getprop keys and does not collect serial numbers or pull user files.

## Resource-only review workflow

Run 88 downloads and extracts both ROM archives and then builds a bounded review pack from donor media/resource paths. The pack is limited to PNG/JPG/WebP/AVIF, OGG/MP3/WAV/M4A/FLAC, and TTF/OTF files under wallpaper, lockscreen, ringtone, notification, alarm, audio, font or theme paths; per-file maximum 32 MiB and total maximum 300 MiB. It excludes APK/JAR/SO/ELF, firmware, system configuration and flashable packaging. The artifact is a review pack only; file format/content and license checks still need to be completed before use.

Run 88: https://github.com/Rvkss/PayloadActions/actions/runs/48914406783

## Release gates still closed

- No donor APK/JAR/native binary approved for direct integration.
- No HyperOS SystemUI, Settings, launcher, Camera, telephony or Security Center port approved.
- No flashable ZIP or Magisk module produced.
- Full Android 16 source sync/build has not completed; measured GitHub runner capacity is insufficient for the documented 64 GiB RAM / 400 GiB free disk gate.
- India runtime identity, Jio 5G/VoLTE/IMS, Wi-Fi, Bluetooth, GPS and camera tests remain outstanding.

## First-wave permission reference counts

The static permission audit records the following manifest permission-reference totals for the same five review candidates. The third column counts requests not defined by the target permission inventory; it is not a count of permissions proven necessary at runtime.

| App | Permission references | Not defined by target inventory |
|---|---:|---:|
| Sound Recorder | 61 | 44 |
| Theme Manager | 72 | 53 |
| File Explorer | 76 | 60 |
| Gallery | 85 | 75 |
| WallpaperOS3 | 53 | 40 |

The aggregate audit reports 8,306 requests across 354 APKs, with 5,782 references absent from the target permission inventory. Static audit flags no privileged or signature-protected requests in these five rows; that result must not be read as permission safety because package signing, MIUI Binder APIs, provider services, SELinux domains and runtime behavior remain unresolved. In particular, manifest names may be vendor-defined, malformed, or declared by the donor only.

## Latest workbench validation

GitHub Actions integration-workbench validation run 48914847896 completed successfully. The device-patch job verified that the 4 GB Dalvik heap patch applies cleanly to the exact pinned camellia device tree, verified the `lineage_camellia-bp4a-userdebug` lunch target and confirmed the AOSP 4 GB heap profile exists. Static validation also passed shell syntax, local-manifest XML, patch-format and explicit safety-gate checks; all seven pinned source commit existence checks passed. This is patch applicability and source-pin validation only; it is not a full source sync, ROM compile, boot test or handset validation.
