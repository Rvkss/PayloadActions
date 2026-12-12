# HyperOS 3 resource asset triage — 2026-12-12

Target: camellia / Redmi Note 10T 5G India (M2103K19I).
Donor: beryl / HyperOS 3 Android 16 OS3.0.303.0.WOQINXM.

## Inventory-derived candidate set

The recovered extraction inventory from GitHub Actions run 87 was downloaded and inspected locally. Its donor filesystem index contains 6,518 files. A path-and-extension filter for user-facing media/resource trees found 739 candidate records totaling 234,188,788 bytes (about 223.3 MiB):

| Extension | Candidate records |
|---|---:|
| PNG | 290 |
| OGG | 263 |
| JPG | 127 |
| TTF | 40 |
| OTF | 18 |
| MP3 | 1 |
| **Total** | **739** |

These are inventory records, not yet extracted/validated asset bytes. The inventory records do not prove that each file is a wallpaper, sound, or compatible font. The actual extraction workflow run 88 will create a separate bounded resource-only review ZIP and a manifest with SHA-256 hashes. The filter is restricted to image/audio/font extensions and paths containing wallpaper, lockscreen, ringtone, notification, alarm, audio, font or theme terms. Maximum single file is 32 MiB and maximum uncompressed pack is 300 MiB.

## Explicit exclusions

- No APK, JAR, SO, ELF, firmware, boot, vendor, odm, modem, init RC, permission XML, overlay XML or system configuration is included.
- Xiaomi theme package payloads .mrc and metadata .mrm are excluded because their format/parser and runtime requirements have not been validated.
- No files are copied into the target ROM tree by this workflow.
- The output is a review artifact only, not a flashable ZIP and not an installable Magisk module.

## India device identity

The upstream camellia libinit has an explicit runtime variant row for ro.boot.hwc=India plus ro.boot.product.hardware.sku=camellia, setting the model to M2103K19I / Redmi Note 10T 5G. The India RSC file configs/rsc/camelliain/ro.prop exists. The shared product makefile still has a Global build fingerprint; do not change it until the actual handset's stock build/vendor fingerprints and boot HWC/SKU/RSC are captured and compared with the exact India V14.0.6.0.TKSINXM firmware.

Read-only capture helper: tools/capture-camellia-india-identity.sh. It collects only selected getprop values, not serial number or user data, and makes no partition changes.

## Current status

- Inventory-based media candidate count completed.
- Bounded extraction/review workflow added; run 88: https://github.com/Rvkss/PayloadActions/actions/runs/48914406783
- Raw resource pack and hash manifest await run 88 completion.
- No resource has been installed or integrated into the ROM.
- No India fingerprint/product identity change has been made.
