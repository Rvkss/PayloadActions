# HyperOS 3 resource extraction and India identity follow-up — 2026-12-12

## Completed extraction artifact

GitHub Actions run 48914406783 completed successfully:
https://github.com/Rvkss/PayloadActions/actions/runs/48914406783

Artifact: `camellia-rom-extraction-inventory`
- Artifact ID: `16591055108`
- Size: 203,564,872 bytes
- SHA-256: `2b45b66aa1990d791d0062ce4cc4e45d6cbcd4de833b833e6b458beef9e72657`
- The ZIP contains component/APK/framework/native audit JSON plus the resource-only review ZIP and resource manifest.

The resource-only pack contains 739 files (234,188,788 uncompressed bytes; approximately 223.3 MiB). Every one of the 739 manifest records was checked against the ZIP: all paths exist and all recorded sizes and SHA-256 hashes match (0 mismatches).

## Resource inventory breakdown

| Category | Files |
|---|---:|
| Wallpaper images | 87 |
| Ringtones | 28 |
| Notification sounds | 21 |
| Alarm sounds | 9 |
| UI/system audio | 206 |
| Font files | 58 |
| Theme preview/assets | 330 |
| **Total** | **739** |

Extensions: 290 PNG, 263 OGG, 127 JPG, 40 TTF, 18 OTF and 1 MP3.

The resource ZIP is a review/extraction artifact only. No resource was copied into the LineageOS tree, installed on the handset, or placed into a flashable ZIP. Font licensing/redistribution, audio licensing, image suitability, display-density/layout, and Android resource integration still require individual review. Theme preview files are not complete theme packages. Do not install the donor theme manager or import opaque theme package formats based on this inventory.

## Verified India handset identity

Read-only properties supplied by the device owner on 2026-12-12:
- Model `M2103K19I`; product/vendor/ODM device `camellia`
- `ro.boot.hardware=mt6833`
- `ro.boot.hwc=India`
- `ro.boot.product.hardware.sku=camellia`
- `ro.boot.rsc=camelliain`
- Stock incremental `V14.0.6.0.TKSINXM`
- Product fingerprint: `Redmi/camellia_in/camellia:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor fingerprint: `Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor security patch `2023-09-01`
- Slot `_a`; verified boot state `orange`

This matches the India HWC/SKU libinit row and India RSC selector name in the pinned device tree. The runtime property `ro.vendor.mediatek.rsc_name` was empty in the capture; the boot selector `ro.boot.rsc=camelliain` is present. This does not by itself prove effective post-boot RAT selection or Jio IMS/5G operation.

Do not collapse the Android 13 product fingerprint and Android 12 vendor fingerprint into one value. Keep India-specific connectivity firmware bytes; the full proprietary-source audit reports 1,280/1,280 source paths resolved, with eight India connectivity firmware files intentionally differing from Global-derived hashes.

## Build and port disposition

- India identity evidence gap: closed for this captured stock snapshot.
- India RSC effective runtime/radio test: still open.
- Resource archive extraction and SHA-256 verification: complete.
- Direct donor APK/JAR/native transplant: still blocked. Static analysis found 0 signer matches across 43 same-package variants, 133 donor APKs referencing Xiaomi/MIUI types, 900 donor native records with unresolved target dependency names, and 114 machine mismatches.
- Full Android 16 source sync and ROM compilation: not complete. The prior measured GitHub runner has 15 GiB RAM and 86 GiB free disk; project build gate is 64 GiB RAM and 400 GiB free fast storage.
- No flashable ZIP, Magisk module, boot test, or user-device flash has been produced or authorized.

## Next safe engineering sequence

1. Review the 87 wallpaper candidates for dimensions, visual suitability and duplication; keep a curated shortlist separate from the raw archive.
2. Separate sound categories and review metadata/format; avoid bundling copyrighted audio unless redistribution rights are clear.
3. Review font metadata and licensing before any packaging; do not blindly replace system fonts.
4. On a suitable x86_64 build host, complete full LineageOS 23.2 sync, then reconcile the India SKU/product build identity without inventing fingerprints.
5. Run VINTF, SELinux, AVB, package/signature and partition-assert checks; only then create a non-flashable test artifact for independent review.
6. Test boot, RSC selection, Jio SIM/IMS/VoLTE/5G and all hardware on an expendable M2103K19I before any daily-device flash.
