# India vendor fingerprint reconciliation — 2026-12-12

STATUS: BLOCKED

## Conflicting evidence

The user handset's read-only getprop capture in `USER_DEVICE_INDIA_IDENTITY_CAPTURE_2026-12-12.md` reports:

`ro.vendor.build.fingerprint=Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`

The exact India stock partition audit in `INDIA_SKU_BUILD_IDENTITY_AUDIT.md` reports the extracted vendor partition value as:

`Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`

Both refer to Android 12 vendor / the same TKSINXM build, but the product path segment differs (`camellia_in` vs `camellia`). The stock product fingerprint is also distinct and is recorded by the stock partition audit as `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`; the runtime capture's `ro.build.fingerprint` is not the same property as `ro.product.build.fingerprint`.

## Decision

- Do not hardcode either vendor fingerprint into the India product makefile while this discrepancy is unresolved.
- Keep the verified India `PRODUCT_MODEL := M2103K19I` and `ro.product.mod_device=camellia_in_global` product identity, and remove the guessed `PRODUCT_VENDOR_PROPERTIES` override.
- Preserve the vendor partition's own stock property source during extraction/build; do not replace it with the Android 16 platform fingerprint.
- Before release, inspect the exact extracted TKSINXM `vendor/build.prop`, the actual handset runtime property capture (including `ro.vendor.build.fingerprint` and `ro.product.vendor.build.fingerprint`), and generated Android 16 `out/target/product/camellia/vendor/build.prop`. Explain any runtime-vs-partition difference before deciding the value.
- The build script must refuse the ROM build unless this file is updated to `STATUS: VERIFIED` with a single `VERIFIED_VENDOR_FINGERPRINT=<exact value>`. After building, it must assert the generated vendor build.prop contains that exact value.

No vendor fingerprint is approved by this checkpoint. No ROM build or flash is permitted until this reconciliation is complete.
