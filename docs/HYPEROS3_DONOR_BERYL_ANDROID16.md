# HyperOS 3 Android 16 donor candidate — Redmi Note 14 5G (beryl)

Status: donor candidate identified from a firmware index that points to Xiaomi CDN links. The archive has **not** yet been downloaded or inspected in this repository.

## Selected India package

- Device: Redmi Note 14 5G / POCO M7 Pro 5G
- Codename: `beryl`
- SoC: MediaTek Dimensity 7025-Ultra (Xiaomi India specification)
- Region: India / INXM
- OS: HyperOS 3.0, Android 16
- Build: `OS3.0.303.0.WOQINXM`
- Recovery ZIP filename: `beryl_in_global-ota_full-OS3.0.303.0.WOQINXM-user-16.0-ec2e1f86e6.zip`
- Published file MD5 prefix/full value: `ec2e1f86e6513e25a040d09e48f88f8f`
- Reported release date: 2026-11-11
- Reported security patch: 2026-10-01

The firmware indexes describe this as an untouched official Xiaomi recovery package and list the MD5, but they do not publish a SHA-256. Treat the MD5 only as a preliminary download-integrity cross-check, not as proof of authenticity. On acquisition, record the actual URL, file size, SHA-256, ZIP test result, package metadata and payload partition list before using any content.

## Why this donor

It is a same-brand, same-India-region, Android 16 HyperOS 3 package on a MediaTek device. Xiaomi specifies the donor as Dimensity 7025-Ultra, while camellia is MT6833 / Dimensity 700: these are different SoC platforms, not interchangeable device trees. It is suitable for investigating portable Xiaomi framework resources and apps only. It is **not** a hardware-compatible ROM base: no beryl kernel, boot chain, vendor, modem, firmware, DTBO, fstab, init, HAL, display/camera overlay or device configuration should be copied to camellia.

## Required inventory before port decisions

1. Preserve the untouched downloaded archive and record SHA-256.
2. Test ZIP integrity and list every entry.
3. Extract payload partitions with a payload-aware tool; record all image names and sizes.
4. Inspect system, system_ext and product filesystem contents; identify EROFS/ext4 before extraction.
5. Build APK package/version inventory and compare shared UID, signing certificate, privileged permission and framework dependencies.
6. Categorize each component as portable app/resource, framework-coupled, or hardware/device-bound.
7. Compare donor framework SDK/build fingerprint against the LineageOS 23.2 Android 16 camellia base before attempting any merge.

## Inventory helper

`tools/rom_inventory.py` produces a JSON report for a recovery ZIP and, optionally, a previously extracted directory tree. It is read-only and does not flash or repack anything.

Example:

```bash
python3 tools/rom_inventory.py donor.zip --out donor-inventory.json
python3 tools/rom_inventory.py donor.zip --tree extracted/system --out donor-apks.json
```

APK package metadata is populated when `aapt` is installed. The report still lists APK paths and sizes if aapt is unavailable.

## Source record

- Firmware index entry: https://rom.123wen.cn/en/firmware/redmi-note-14-5g-beryl/in/os3.0.302.0.woqinxm/
- The page states that the recovery and fastboot links point to Xiaomi CDN hosts; checksum listed above is MD5, not SHA-256.
