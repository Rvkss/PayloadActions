# Camellia HyperOS 3 UI Magisk module v0.1

This ZIP is assembled only after Android 16 API 36 `idmap2` successfully maps both RRO APKs against the pinned LineageOS 23.2 camellia target APKs. It contains:

- `system/product/overlay/SystemUIOverlayCamellia.apk`
- `system/product/overlay/SettingsOverlayCamellia.apk`
- `system/product/priv-app/MIUIOneUILauncher/MIUIOneUILauncher.apk` (built from this repository's launcher source)
- `system.prop` with the 4GB Dalvik heap profile values.

## Install / rollback

Install from the Magisk app's Modules section using this ZIP, then reboot. To roll back, disable or remove **Camellia HyperOS 3 UI Integration** in Magisk and reboot. This module does not flash boot, vendor, modem, firmware, or other partitions.

## Compatibility boundary

The launcher APK is a separately built app placed under product/priv-app; this does not replace the stock launcher package or grant it platform-signature privileges. RRO APKs are test-key signed and are included only after target mapping succeeds. idmap2 mapping is not a substitute for OverlayManager/runtime handset testing. Do not treat this package as a complete ROM or as proven safe for handset installation until device-specific runtime validation is completed.
