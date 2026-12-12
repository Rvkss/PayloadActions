# Camellia HyperOS 3 UI Magisk module v0.2

The CI pipeline builds three API 36 RRO APKs (SystemUI, Settings, Framework). Only SystemUI and Settings are included in this module after their resource mappings pass `idmap2` against the pinned LineageOS 23.2 camellia target APKs.

Contents:
- `system/product/overlay/SystemUIOverlayCamellia.apk`
- `system/product/overlay/SettingsOverlayCamellia.apk`
- `system/product/priv-app/MIUIOneUILauncher/MIUIOneUILauncher.apk`
- `system.prop` with the 4GB Dalvik heap profile.

FrameworkOverlayCamellia is built as a manifest-only artifact and intentionally not installed because it has no verified framework resource mapping.

## Rollback

Disable or remove **Camellia HyperOS 3 UI Integration** in Magisk and reboot. This module does not flash boot, kernel, vendor, modem, firmware, odm, dtbo, or vbmeta.

## Compatibility boundary

The launcher is a separate app and does not replace Xiaomi's stock launcher package or gain platform-signature privileges. The overlays are test-key signed. Successful `idmap2` mapping proves resource mapping only, not OverlayManager placement, SELinux behavior, or handset runtime activation. Do not flash/install until device-specific runtime and rollback review is complete.
