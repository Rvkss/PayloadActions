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

## Exact stock vendor evidence recovered — 2026-12-12

Focused workflow Run #5 (48944769989) completed SUCCESS on the carryforward branch. Job 150537858129; artifact 16603714919 (camellia-india-ipsec-mon-focused-review). GitHub artifact digest and independently downloaded ZIP SHA-256 both equal:

b649418a9c781122898756fe691ccfe175b080ee0ade03f4e38255dbe6983e0b

The report records the exact extracted filesystem/vendor/build.prop SHA-256 9e54261d70fae45a47b6910a338881fc1f62129493d09414d788137ca46bc74c and line 17:

ro.vendor.build.fingerprint=Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys

This confirms the stock partition property differs from the already-existing handset Run 96 ro.vendor.build.fingerprint value (Redmi/camellia_in/camellia:12/...). It does not yet explain whether init/property overrides, partition overlay, or build-time property generation causes the runtime difference. Do not pick either value or hardcode an override until source precedence is established. The stock ro.product.vendor.model is M2103K19C in this vendor partition despite the India handset model M2103K19I; treat it as another product/vendor identity split to reconcile, not a value to blindly transplant.

Additional report findings:
- ipsec_mon is an AArch64 Android 12 PIE executable, 45,824 bytes, SHA-256 fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f.
- Its DT_NEEDED entries are libcutils.so, liblog.so, libforkexecwrap.so, libifcutils_mtk.so, libc++.so, libc.so, libm.so, libdl.so. The report found vendor-local providers for libforkexecwrap.so and libifcutils_mtk.so; the other six are not in vendor and must be resolved against Android system/VNDK linker namespaces, not called missing globally.
- ipsec_mon.rc hash is 6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1; it runs /vendor/bin/ipsec_mon as system with groups net_admin net_raw system misc and capabilities NET_ADMIN NET_RAW.
- Vendor VINTF manifest declares MTK radio extension instances mtkSlot1/2 and mtkSmartRatSwitch1/2, and target-level 5. This is stock Android 12 vendor evidence, not proof of Android 16 check_vintf compatibility or working IMS.
- Vendor build.prop has ro.vendor.md_auto_setup_ims=1, persist.vendor.ims_support=1, and persist.vendor.mtk_dynamic_ims_switch=1; these are configuration clues only, not a Jio VoLTE/5G test.
- Extracted filesystem mode/ownership warnings were present in the old extraction process; do not treat mode bits from this image extraction as authoritative. File content and SHA-256 are the reliable evidence.

Artifact contents are text/metadata only; no vendor binaries were exported. Report generation initially included NUL bytes from a binary SELinux precompiled policy file being scanned as text. The helper was fixed to skip binary files and the focused workflow trigger now includes the helper path; a new validation run is required for that changed helper. The current successful artifact remains valid evidence for its original report, but not for the corrected report generator.

Status remains BLOCKED until the handset runtime property source and generated Android 16 vendor build.prop can be compared. Run 96 must not be repeated unless a specific missing property is identified.
