# India SKU identity deep review — pinned camellia tree

Date: 2026-12-11
Pinned device tree: `b66891910372565684035903164a1aadb916cd69`

## Confirmed positive support
- `libinit/init_xiaomi_camellia.cpp` has an explicit India variant row: `hwc=India`, `sku=camellia` maps brand Redmi, device camellia, market name Redmi Note 10T 5G, model M2103K19I.
- The same code deliberately keys China/India camellia by both HWC and SKU, because both use SKU `camellia` but differ in HWC. This is correct only if the user's bootloader exposes `ro.boot.hwc=India` and `ro.boot.product.hardware.sku=camellia`; the read-only ADB capture helper checks those properties.
- `configs/rsc/camelliain/ro.prop` exists and sets the India RSC name/path plus MediaTek RAT/network properties. This is positive evidence that the India RSC branch is represented in the tree.
- The source tree preserves per-SKU hardware identity selection in libinit; do not replace it with a generic static model override.

## Remaining identity issue
- `lineage_camellia.mk` sets build-time `PRODUCT_MODEL := M2103K19C` and hardcodes `BuildDesc` / `BuildFingerprint` to the Global MIUI V14.0.6.0.TKSMIXM build.
- Runtime libinit corrects the visible model/brand/device/market name for India, but its source explicitly says it does **not** override the build fingerprint. Therefore an India M2103K19I may still expose the Global fingerprint/build description.
- Do not invent an India fingerprint. Capture it from the exact India V14.0.6.0.TKSINXM stock firmware/handset, compare build description and all relevant system/vendor/odm fingerprint properties, then decide whether a safe per-SKU identity mechanism is possible without breaking OTA, package compatibility or CTS behavior.
- `configs/sku/camellian.prop` is Global M2103K19G and `camellianp.prop` is POCO Global. The India variant is currently represented in libinit and RSC, not by either of those Global SKU prop files.

## Required device-side confirmation
Run `tools/capture-camellia-india-identity.sh` on a Linux host with exactly one USB-debugging-enabled phone. Confirm:
- `ro.product.model=M2103K19I`
- `ro.product.device=camellia`
- `ro.boot.hwc=India`
- `ro.boot.product.hardware.sku=camellia`
- `ro.build.version.incremental=V14.0.6.0.TKSINXM`
- India vendor fingerprint and security patch values

If HWC/SKU do not match the libinit row, stop: do not flash or alter identity logic based on assumptions.

## Decision
The India model identity path is partially implemented upstream; it is not missing wholesale. The Global build fingerprint remains an explicit unresolved mismatch pending exact India stock evidence. No fingerprint patch is staged.
