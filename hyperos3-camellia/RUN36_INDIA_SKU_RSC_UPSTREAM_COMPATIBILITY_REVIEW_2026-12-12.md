# Run 36 — India SKU / RSC / upstream camellia compatibility review
Date: 2026-12-12
Target: Redmi Note 10T 5G India, M2103K19I, SKU camellia, HWC India
Upstream reference: cristidclxvi/android_device_xiaomi_camellia, branch lineage-23.2
Pinned device-tree revision in this project's local manifest: b66891910372565684035903164a1aadb916cd69

## Verified positive matches
- Upstream README lists M2103K19I as Redmi Note 10T 5G with SKU camellia, alongside the related CN/Global/POCO variants.
- Upstream libinit variant table has an explicit row for HWC=India + SKU=camellia and sets model M2103K19I, market name Redmi Note 10T 5G, brand Redmi, device camellia. This matches the handset identity reported by the user.
- Upstream libinit comments explain why HWC is required only for SKU camellia: the same SKU covers CN M2103K19C and India M2103K19I.
- Upstream device.mk copies the camelliain RSC profile into vendor/etc/rsc/camelliain.
- Exact upstream configs/rsc/camelliain/ro.prop declares:
  - RAT N/Lf/Lt/W/G
  - C2K LTE mode 0 and C2K support 0
  - MD1 support 22, MD3 support 0
  - default network 32,32,32,32
  - RSC name camelliain and system/vendor RSC paths camelliain
  This is aligned with the previously captured India handset properties (HWC India, RSC camelliain, India RAT profile, MD1 support 22, C2K disabled).
- Upstream device.mk includes MediaTek IMS product integration and the README explicitly documents VoLTE as working on the developer's tested device. This is source-tree evidence only, not proof of Jio VoLTE on this India handset.

## Important limits / unresolved mismatches
- The upstream maintainer states testing was performed on M2103K19C only. M2103K19I and the other India variant are expected to work but have no reported test confirmation. Treat India hardware as unvalidated until exact-device boot and radio tests.
- lineage_camellia.mk statically declares PRODUCT_MODEL=M2103K19C and a TKSMIXM stock fingerprint. The dynamic libinit source overrides the visible model/brand/device based on HWC+SKU, but its own comments deliberately do not rewrite build_fingerprint. Therefore India build identity/fingerprint and vendor security patch need a deliberate India-specific decision; do not silently ship CN model/fingerprint metadata.
- The upstream BoardConfig uses camellian_gl_defconfig. The earlier kernel inventory found no plain camellian_in_defconfig, only camellian_gl_defconfig and camellian_in_eea_defconfig. No evidence yet proves the EEA config is correct for this India SKU. Keep global-derived config provisional; do not change it solely from naming.
- Generic vendor.prop includes C2K-related properties, while camelliain RSC explicitly disables C2K. Confirm property load precedence and effective runtime values from a built image / booted device before release.
- Eight India-specific Bluetooth/Wi-Fi SOC2 firmware hash differences found in the India stock audit remain preserved. No donor/global firmware replacement is approved.

## Safe decisions
1. Keep the India stock vendor, modem, firmware, RSC and device-specific hardware blobs as the source of truth.
2. Retain the explicit HWC=India + SKU=camellia libinit mapping, subject to source/build verification.
3. Keep camelliain RSC profile; verify it is actually selected at runtime.
4. Do not copy any donor-device kernel, vendor, modem, firmware or HAL binaries.
5. Do not claim Jio VoLTE/5G, camera, touch-panel, fingerprint or India regional behavior tested until exact M2103K19I testing.
6. Do not flash until the full integration, reproducible build, image/partition audit and recovery/restore plan are complete.

## Evidence files inspected
- README.md (model table and explicit test-scope caveat)
- libinit/init_xiaomi_camellia.cpp (variant selection and HWC/SKU mapping)
- device.mk (RSC inclusion and libinit wiring)
- configs/rsc/camelliain/ro.prop (India RAT/C2K/RSC profile)
- lineage_camellia.mk (static CN model and TKSMIXM fingerprint)
- BoardConfig.mk (A/B, dynamic partitions, kernel config, boot geometry)

## Status
This is a source-level compatibility review, not a build, binary validation, runtime test, or release approval.
