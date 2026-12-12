# Run 38 — India build fingerprint and product-variant decision
Date: 2026-12-12
Target handset: Redmi Note 10T 5G India, M2103K19I, camellia, HWC=India
Base tree: cristidclxvi/android_device_xiaomi_camellia @ lineage-23.2
Device tree revision: b66891910372565684035903164a1aadb916cd69

## Current upstream metadata
The upstream lineage_camellia.mk declares:
- PRODUCT_NAME := lineage_camellia
- PRODUCT_DEVICE := camellia
- PRODUCT_BRAND := Redmi
- PRODUCT_MODEL := M2103K19C
- BuildDesc uses V14.0.6.0.TKSMIXM
- BuildFingerprint uses Redmi/camellia/camellia:13/TP1A.220624.014/V14.0.6.0.TKSMIXM:user/release-keys

The upstream libinit variant table correctly maps HWC=India + SKU=camellia to M2103K19I and Redmi Note 10T 5G at runtime. However, the libinit source explicitly does not rewrite build_fingerprint. Therefore runtime model correction does not correct the static Global fingerprint.

## India stock fingerprint evidence
Public firmware metadata for the exact India fastboot package V14.0.6.0.TKSINXM reports:
- Build description: missi_phoneext4_global-user 13 TP1A.220624.014 V14.0.6.0.TKSINXM release-keys
- Build fingerprint: Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys
- Security patch: 2023-09-01
The exact India package MD5 940393ef3cb6e722b8953ad14247dc16 matches the previously verified archive in the project audit. The metadata listing is a secondary source; before embedding a fingerprint literal, cross-check the extracted India stock build.prop/build fingerprint from that exact verified archive.

## Recommended product strategy
Do not globally replace the shared product fingerprint with the India value if the tree is intended to support CN/Global/POCO variants. Add a dedicated India product target (for example lineage_camellia_in) that inherits the common camellia product and applies India-specific product identity/build metadata. Keep the shared libinit HWC+SKU mapping for runtime variant identity.
Before implementing, validate Make inheritance and PRODUCT_BUILD_PROP_OVERRIDES behavior so the child product does not retain duplicate TKSMIXM overrides. The India product target should set M2103K19I and the verified TKSINXM build identity, while the base product remains suitable for other SKUs.
Do not claim this is already implemented; this is a proposed source-tree change.

## Other region-specific safeguards
- Keep India camelliain RSC and stock regional vendor/modem/firmware.
- Preserve the eight India-specific Bluetooth/Wi-Fi firmware hash differences.
- Do not change kernel defconfig based on region name alone.
- Do not import any beryl donor hardware binaries.

## Evidence and citations used during research
- Exact India package/version/MD5: previously completed project India stock archive audit.
- Public firmware fingerprint metadata: https://a1firmware.com/file/redmi-note-10t-5g-android-13-full-dump
- India package listing and exact package MD5: https://xmfirmwareupdater.com/miui/camellia/stable/V14.0.6.0.TKSINXM/
- Upstream product and libinit source inspected at the pinned LineageOS 23.2 device tree.


## Correction after rechecking the existing India SKU build-identity audit

The earlier public firmware listing's fingerprint is the **vendor-side** fingerprint, not the product-side fingerprint. The exact India stock audit already records both partition values, so do not treat the public listing as the sole product fingerprint source.

Verified from the existing India stock partition property audit:
- Product fingerprint: `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor fingerprint: `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`
- Vendor security patch: `2023-09-01`
- Product mod-device: `camellia_in_global`

The upstream LineageOS product currently sets a Global/C build fingerprint override in its product makefile, while the stock India image has distinct product and vendor partition identities. The proposed India product variant must preserve this partition distinction and set the appropriate Android 16 product build identity deliberately; it must not simply copy the vendor fingerprint into product properties or fabricate a unified fingerprint. The exact generated property destinations must be checked in a build output before acceptance.

The product-variant recommendation remains a design proposal only. Before implementing, inspect the pinned Android 16 build system's property generation and product inheritance semantics, then compare the generated system/product/vendor build.prop values against the exact stock partition evidence. No fingerprint or makefile change is approved by this report.

## Status
Source-level metadata analysis and product design recommendation only. No product makefile changed, no fingerprint applied, no build/boot/flash/runtime verification.
