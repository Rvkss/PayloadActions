# HyperOS 3 feature-port for Redmi Note 10T 5G (camellia)

This work area is for a **selective feature port**, not a cross-device full-ROM flash.

## Device and target

- Device: Redmi Note 10T 5G India, model `M2103K19I`, codename `camellia`.
- Hardware: MediaTek MT6833 / Dimensity 700, 4 GB RAM.
- Android base: unofficial LineageOS 23.2 for camellia, Android 16, release tag `23.2-20261208`.
- Device tree: https://github.com/cristidclxvi/android_device_xiaomi_camellia/tree/lineage-23.2
- Exact target ZIP: `lineage-23.2-20261208-UNOFFICIAL-camellia.zip`
- Expected target SHA-256: `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`
- Android 17 / LineageOS 24.0 is not the selected base: it is newer but does not match the Android 16 donor and its first test build was not tested on the India M2103K19I SKU.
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

After the ROM filesystems have been extracted in a suitable Linux workspace, inventory APKs, framework JARs, overlays, permission XMLs and native libraries with `python3 tools/rom_inventory.py /path/to/extracted/rom --out donor_inventory.json --hash`. Run it separately on donor and target trees, then compare the JSON reports. It does not modify the extracted trees.

See `COMPATIBILITY_MATRIX.md` for the current component decisions and release gates.

## Target baseline notes

The published camellia 23.2 tree reports boot, telephony, 5G, VoLTE, cameras, Wi-Fi, Bluetooth, fingerprint and sensors working on its tested M2103K19C device. The Redmi Note 10T India SKU M2103K19I is listed as untested. These results do not guarantee Jio 5G or VoLTE on the user's handset. Its installation guide requires MIUI 14 V14.0.x firmware; the proprietary blobs are from V14.0.6.0.TKSMIXM, so the user's India build V14.0.6.0.TKSINXM needs SKU/firmware comparison before any flash. This project therefore keeps the device-specific MIUI 14 firmware/vendor foundation.

References:
- Device tree and status: https://github.com/cristidclxvi/android_device_xiaomi_camellia
- Target release/checksum: https://github.com/cristidclxvi/android_device_xiaomi_camellia/releases
- Target install and firmware requirements: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-23.2/docs/INSTALL.md


## Conservative inventory comparison

After creating inventories for both extracted trees, compare them with:

```sh
python3 tools/compare_inventories.py donor_inventory.json target_inventory.json --out port_candidates.json
```

The report separates donor-only APKs for deeper metadata inspection, XML requiring manual overlay/permission review, and framework/native files that remain blocked pending dependency mapping. This is triage only: it does not copy files, patch a ROM, or prove compatibility.
