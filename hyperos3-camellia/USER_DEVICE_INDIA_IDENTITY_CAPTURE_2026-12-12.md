# User handset India identity capture — 2026-12-12

Source: read-only `getprop` output supplied by the device owner from the Redmi Note 10T 5G. No serial number, account data, or personal files were collected.

## Captured properties

| Property | Value |
|---|---|
| `ro.product.model` | `M2103K19I` |
| `ro.product.device` | `camellia` |
| `ro.product.vendor.device` | `camellia` |
| `ro.product.odm.device` | `camellia` |
| `ro.build.version.release` | `13` |
| `ro.build.version.sdk` | `33` |
| `ro.build.version.incremental` | `V14.0.6.0.TKSINXM` |
| `ro.build.fingerprint` | `Redmi/camellia_in/camellia:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys` |
| `ro.vendor.build.fingerprint` | `Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys` |
| `ro.vendor.build.security_patch` | `2023-09-01` |
| `ro.boot.hardware` | `mt6833` |
| `ro.boot.hwc` | `India` |
| `ro.boot.product.hardware.sku` | `camellia` |
| `ro.boot.rsc` | `camelliain` |
| `ro.boot.slot_suffix` | `_a` |
| `ro.boot.verifiedbootstate` | `orange` |

The capture also showed `ro.vendor.mediatek.rsc_name` empty and `ro.boot.vbmeta.device_state` empty. The separate boot property `ro.boot.rsc=camelliain` is present; do not infer the runtime vendor RSC service selection from the empty vendor property alone.

## Assessment

- The handset's reported model, codename, hardware family, HWC, SKU and boot RSC match the India `camelliain` variant represented by the pinned camellia device tree.
- Product and vendor fingerprints are intentionally different Android generations (Android 13 product; Android 12 vendor) but share the exact India build identifier `V14.0.6.0.TKSINXM`. Preserve these as separate partition identities.
- Vendor security patch is `2023-09-01`; keep this distinct from the Android 16 platform security patch.
- Slot is `_a`; verified boot state is `orange`, consistent with an unlocked/test boot chain context.
- This capture resolves the previously missing handset HWC/SKU/RSC identity evidence for this snapshot. It does not prove that a future custom ROM selects the India RSC at runtime or that Jio IMS/5G works.

## Build implications

1. Keep the India SKU libinit row: `hwc=India`, `sku=camellia`, model `M2103K19I`.
2. Keep the India `camelliain` RSC profile and India-specific firmware/blob hashes.
3. Do not copy Beryl hardware partitions or Global connectivity firmware.
4. Do not invent or collapse product/vendor fingerprints. Any build identity change must be based on the corresponding partition's verified stock identity.
5. No flash authorization is implied. Build, static VINTF/SELinux/AVB checks and expendable-device runtime validation remain required before a user-device flash.
