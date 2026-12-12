# Run 39 — Android 16 build.prop fingerprint generation audit
Date: 2026-12-12
Target: LineageOS 23.2 / Android 16 camellia India product
Pinned Android build-system revision: LineageOS/android_build @ e5aaa62172df0f321e68133fa30f42316376bfe8
Device-tree reference: cristidclxvi/android_device_xiaomi_camellia @ b66891910372565684035903164a1aadb916cd69

## Source-level findings
Inspected `core/sysprop.mk` in the pinned Android build-system branch.
- `generate-common-build-props` evaluates `PRODUCT_BUILD_PROP_OVERRIDES` before writing partition identity fields.
- It emits `ro.product.<partition>.brand/device/manufacturer/model/name` for each partition.
- It emits `ro.<partition>.build.fingerprint?=${BuildFingerprint:-$(BUILD_FINGERPRINT_FROM_FILE)}` using shell `?=` semantics, so an already-defined partition-specific fingerprint is not overwritten by the common fallback.
- Therefore the common `BuildFingerprint` override is a fallback used across generated partition build properties; explicit partition property files can retain their own fingerprint. The output of the actual Android 16 build must be inspected to confirm which input wins for product/vendor/system.

## India-specific implications
The existing exact India stock audit records:
- Product fingerprint: `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor fingerprint: `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor SPL: `2023-09-01`
- Product mod-device: `camellia_in_global`

The upstream camellia product makefile's shared Global `BuildFingerprint` override is not an India identity. The stock vendor partition's fingerprint/SPL must be preserved from the India vendor source; do not replace it with Android 16 platform values. The Android 16 system/product build identity needs a dedicated decision and generated-output check.

## Safe next implementation approach
1. Keep the common camellia hardware/device tree and runtime HWC+SKU libinit mapping.
2. Create a dedicated India product target only if it can override model/build identity cleanly without contaminating CN/Global/POCO product variants.
3. Preserve the exact India vendor partition fingerprint and SPL from the extracted vendor properties.
4. Set product/system build identity from verified India stock/product policy, not from the vendor fingerprint or a secondary firmware listing.
5. Build once on the qualified host, then inspect every generated partition build.prop (system, system_ext, product, vendor, odm) and compare to the intended identity matrix before packaging.
6. Do not claim CTS/Play Integrity or certification status from fingerprint matching alone.

## Status
Source-level build-system audit only. No product makefile was changed, no generated build.prop exists, no compile or device test was performed. Fingerprint policy remains REVIEW / BLOCKED pending an India-specific product decision.
