# HyperOS 3 feature-port for Redmi Note 10T 5G (camellia)

This work area is for a **selective feature port**, not a cross-device full-ROM flash.

## Device and target

- Device: Redmi Note 10T 5G India, model `M2103K19I`, codename `camellia`.
- Hardware: MediaTek MT6833 / Dimensity 700, 4 GB RAM.
- Android base: unofficial LineageOS 23.2 for camellia, Android 16, release tag `23.2-20261208`.
- Device tree: https://github.com/cristidclxvi/android_device_xiaomi_camellia/tree/lineage-23.2
- Kernel and device-specific vendor stack stay camellia-native. Keep boot/kernel, vendor, odm, modem/radio firmware, dtbo, vbmeta and other hardware partitions from the target/device firmware. Never flash beryl bootloader, modem, vendor or firmware partitions to camellia.

## HyperOS donor

- Donor device: Redmi Note 14 5G India (beryl).
- Donor build: `OS3.0.302.0.WOQINXM`, Android 16.
- Fastboot package: `beryl_in_global_images_OS3.0.302.0.WOQINXM_20260828.0000.00_16.0_in_b525445131.tgz`
- Expected MD5: `b5254451312583db4d80a560c3272c59`
- Package information: https://xmfirmwareupdater.com/hyperos/beryl/stable/OS3.0.302.0.WOQINXM/
- Official Xiaomi CDN is the intended download source; use the checksum before analysis.

## Non-negotiable compatibility rules

1. The donor is an **app/resource source only** until each component is proven compatible.
2. Do not replace camellia boot, vendor, odm, modem, firmware, dtbo, vbmeta, or partition layout with beryl images.
3. Do not blindly copy framework jars, native libraries, permissions XML, overlays, init scripts, SELinux policy, or Xiaomi services across devices.
4. Keep MediaTek IMS/RIL and the camellia telephony stack intact. Jio 5G, VoLTE, SMS and emergency calling are release-blocking tests.
5. A successful archive audit or build is not proof of boot, radio, camera, fingerprint, charging, thermal or SELinux correctness.
6. No flashable ZIP is produced by the audit step. Device flashing is intentionally excluded until integration and testing are complete.

## Port priority

- Low risk: wallpapers, ringtones, fonts, icons and static resources after licensing/format checks.
- Medium risk: launcher and Settings APKs only after SDK/API, signature, overlay and dependency analysis.
- High risk: SystemUI, Control Center, Xiaomi framework extensions, security center and proprietary Xiaomi services. Port only with dependency mapping and compatibility shims; do not replace core Android framework blindly.
- Exclude features requiring unsupported hardware or incompatible vendor interfaces.

## First analysis pass

Run `python3 tools/audit_rom_inputs.py --donor /path/to/beryl_fastboot.tgz --target /path/to/lineage-23.2-camellia.zip`.

The script is read-only: it checks the donor MD5, inventories both archives, flags protected donor partitions, and writes a JSON report. It does not extract, modify, flash, or build a ROM.

## Target baseline notes

The published camellia 23.2 tree reports boot, telephony, 5G, VoLTE, cameras, Wi-Fi, Bluetooth, fingerprint and sensors working on its tested device. The Redmi Note 10T India SKU is listed as expected but not yet independently tested by that maintainer. Its installation guide requires MIUI 14 V14.0.x firmware; the proprietary blobs are from V14.0.6.0. This project therefore keeps the device-specific MIUI 14 firmware/vendor foundation.

References:
- Device tree and status: https://github.com/cristidclxvi/android_device_xiaomi_camellia
- Target release/checksum: https://github.com/cristidclxvi/android_device_xiaomi_camellia/releases
- Target install and firmware requirements: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-23.2/docs/INSTALL.md
