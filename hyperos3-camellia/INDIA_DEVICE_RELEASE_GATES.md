# Camellia device release gates — India SKU

Date: 2026-12-11

## Exact device support boundary
- Target model: Redmi Note 10T 5G India, M2103K19I, codename camellia, MediaTek MT6833.
- The upstream LineageOS 23.2 device tree lists M2103K19I as supported but explicitly untested by its maintainer; the tested handset is M2103K19C. Do not describe an M2103K19I build as hardware-tested until the India model itself is tested.
- The upstream device tree requires MIUI 14 Android 13 V14.0.x firmware. Keep the user's India firmware branch; do not replace it with Global or Beryl firmware.
- The source tree's product model/fingerprint defaults are Global/C variant. Derive any India identity changes from actual M2103K19I stock properties and verified stock build metadata. Never invent a fingerprint or spoof model identity to silence checks.

## Recovery and boot-chain constraints
- This device has no dedicated recovery partition. Recovery is bundled inside boot.img with the kernel.
- The upstream installation documentation says TWRP and OrangeFox cannot be used for its package/install flow; use only the recovery built into the matching ROM boot image.
- Never relock the bootloader while an unofficial/test-key ROM is installed.
- Keep camellia's boot, vendor_boot if present, vendor, odm, modem/radio, dtbo, vbmeta and firmware. Never substitute Beryl partitions.

## India proprietary blob extraction
Before any release build:
1. Verify the connected handset's model, codename, SKU/RSC/hardware IDs, slot, build fingerprint, Android version and incremental build.
2. Confirm the exact India stock baseline and extract blobs from that device or its matching India fastboot firmware.
3. Reconcile the eight known India-vs-Global connectivity firmware hash differences; keep the India copies.
4. Run the device tree's blob extraction/fixup pipeline and inspect the generated vendor tree for missing or duplicate files.
5. Confirm modem, IMS, carrier config and vendor firmware remain India-specific; test Jio SIM registration, VoLTE, 5G, SMS and mobile data on the actual M2103K19I.

## Release acceptance tests
- Clean boot and repeated reboot; boot slot and AVB state.
- Recovery entry, A/B OTA metadata and rollback/recovery plan.
- Data encryption/decryption and factory reset from the supported recovery.
- SIM detection, incoming/outgoing calls, SMS, LTE/5G data, Jio VoLTE and IMS registration.
- Wi-Fi, Bluetooth, GPS, NFC if present, camera front/rear/video, fingerprint, audio/microphone, charging, USB and sensors.
- Thermal stability, suspend/deep sleep, 4GB RAM pressure, app reloads and zygote stability.
- OTA update and rollback on a spare/test handset.

## Hard release gate
No flashable ZIP or user-device flash until the India SKU has passed these tests on a spare/test device. Static audits and CI source checks are not substitutes for hardware testing.
