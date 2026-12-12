# HyperOS 3 Gallery and resource dependency triage — 2026-12-12

Target: Redmi Note 10T 5G India, M2103K19I / camellia / MT6833.
Target base: LineageOS 23.2 / Android 16.
Donor: beryl India Global HyperOS 3, OS3.0.303.0.WOQINXM (Android 16).
Evidence: recovered read-only inventory artifact from workflow run 48914406783, artifact 16591055108 (`camellia-rom-extraction-inventory`). This report records static analysis only.

## 1. Gallery APK/API compatibility

- Donor candidate: `product/priv-app/MIUIGalleryGlobal/MIUIGalleryGlobal.apk`, package `com.miui.gallery`.
- Target inventory has AOSP `product/app/Gallery2/Gallery2.apk` (`com.android.gallery3d`), not a same-package MIUI Gallery counterpart. Do not treat the two packages as drop-in replacements.
- Donor Gallery references 37 MIUI framework classes not found in the target framework inventory.
- The missing references cluster around:
  - MiShare Binder contracts (`IMiShareService`, discover/state/task callbacks and related models).
  - Xiaomi Mirror manager/menu APIs.
  - Mimotion utility API.
  - MIUI account, backup, display-feature and theme/resource APIs.
- The static audit maps these missing classes to MIUI framework providers absent from the target framework JAR inventory. This is a provider/API gap, not something solved by copying Gallery APK alone.
- The donor Gallery APK's own v3 certificate verifies, but it has no same-package target counterpart for signer equality. A verified donor signature does not authorize privileged installation or shared-UID use.
- Permission review has 75 of 85 Gallery permission requests flagged for target-definition review in the static XML inventory. These flags require checking against Android 16 platform permission definitions and component behavior; they are not a blanket statement that every permission is invalid.

## 2. Gallery native-library result

- 28 arm64 native library records were found embedded in donor MIUI Gallery.
- Most listed Gallery libraries have no unresolved dependency names in the static target inventory and no ELF machine mismatch.
- One Gallery native record, `libvideo_extra_interpolator_mialgo.so`, has two unresolved target dependency names:
  - `libmialgo_utils.so`
  - `libxmi_slow_motion_mein.so`
- This does not establish that either library can safely be borrowed from beryl. They are associated with Xiaomi image/slow-motion processing and require exact camellia MT6833 ABI, symbol, linker-namespace and camera-pipeline validation. Do not copy donor camera/ML libraries or change the camellia camera HAL/vendor stack to satisfy them.
- Other Gallery libraries such as `libmigalleryffmpeg.so`, `libmiocr.so`, `libmiocr_wrapper.so`, `libmitranscoder.so`, `libretriever_phone.so` and `libvlcjni.so` have no unresolved dependency names in this inventory comparison. This is only a dependency-name check, not a proof of runtime loadability or API compatibility.

## 3. Gallery integration decision

**Do not replace target Gallery2 or package donor MIUI Gallery in the current integration pass.**

Possible later path, only after the Android 16 build exists:
1. Decide whether Gallery is a desired standalone app or whether only selected visual/media features are wanted.
2. Map each MiShare, Mirror, Mimotion, account, backup and theme API to an existing target provider or a separately reviewed compatibility service.
3. Re-run ELF dependency closure against the exact camellia target vendor/system linker namespaces and validate symbols/ABI.
4. Reconcile all 85 permission requests with Android 16 definitions, privapp allowlists, signer/shared UID and SELinux.
5. Build in a disposable product configuration and test local photo browsing, camera/gallery handoff, editing/export, video playback, sharing, reboot and storage permissions on an expendable M2103K19I.

No provider shims, permission bypasses, donor framework JARs or beryl camera binaries are approved by this report.

## 4. Resource-only donor asset pack

The recovered resource review ZIP contains 739 path-filtered files totaling 234,188,788 bytes (about 223.3 MiB). Its JSON manifest records per-file SHA-256 hashes. The review filter includes:
- image files in wallpaper/theme/lockscreen paths;
- audio files in ringtone, notification and alarm paths;
- font files and theme preview images.

Path keyword counts (overlapping categories; not unique semantic asset counts):
- wallpaper keyword: 88
- lockscreen keyword: 6
- ringtone keyword: 30
- notification keyword: 63
- alarm keyword: 10
- font keyword: 88

The pack is a review artifact, not a target ROM payload. Theme package payloads, APK/JAR/SO, ELF, init/config, firmware, vendor/ODM, modem, boot-chain and overlay APK/XML content are not part of this resource-only pack. File presence and hashes do not establish licensing, correct locale/density, resource mapping or runtime compatibility. No asset has been installed.

## 5. Source and safety invariants

- Preserve camellia MT6833 kernel/vendor/ODM/modem/firmware/DTBO/vbmeta and camera/audio/sensor/display/power HALs.
- Never import beryl MT6855-family hardware images or binaries.
- Keep the India M2103K19I / HWC=India / SKU=camellia / RSC=camelliain identity and India stock radio firmware.
- Jio IMS, VoLTE, SMS over IMS and 5G remain untested runtime release gates.
- Full Android 16 source sync and ROM compile are not complete. No flashable ZIP or handset test is claimed.
- Automatic donor copy and flashing remain disabled; this report does not authorize flashing the daily handset.
