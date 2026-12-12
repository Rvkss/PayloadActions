# India IMS / VINTF / RSC cross-check — 2026-12-12

Target: Redmi Note 10T 5G India (M2103K19I / camellia / MT6833).
Target base: LineageOS 23.2 / Android 16.
Device tree revision: `b66891910372565684035903164a1aadb916cd69`.
MediaTek IMS source revision: `32a265afc6a297b20e8c8a4c870133de0e188884`.
India stock source: MIUI V14.0.6.0.TKSINXM, read-only firmware audit run 48924247964.

## 1. Radio and IMS VINTF wiring

The pinned camellia device manifest is version 4.0, target-level 6. It declares:
- Android radio HIDL 1.2 and 1.6 for the MTK RIL instances, including `imsAospSlot1` and `imsAospSlot2`.
- Android radio config HIDL 1.3.
- MediaTek `vendor.mediatek.hardware.mtkradioex@3.0`, including `imsSlot1` and `imsSlot2`, plus the expected MTK radio assistance/RCS/slot interfaces.
- The MTK video telephony HIDL `vendor.mediatek.hardware.videotelephony@1.0::IVideoTelephony/default`.
- Supporting MediaTek camera, composer, mmagent, mms, netdagent and NVRAM HALs.

The device makefile inherits `vendor/mediatek/ims/ims.mk`. That makefile packages `ImsService` and copies the `com.mediatek.ims` privileged permission allowlist. The device's own static TelephonyOverlay sets both:
- `config_ims_mmtel_package=com.mediatek.ims`
- `config_ims_rcs_package=com.mediatek.ims`

The pinned IMS makefile intentionally does not include its generic `mtk-ims` and `mtk-ims-telephony` RROs: the latter would select `com.android.service.ims` for RCS, which is not packaged in this Lineage product. The device overlay is therefore the intended MMTEL/RCS package selector.

These are coherent source-wiring signals, not proof that the radio services register, IMS binds, or Jio provisioning succeeds at runtime.

## 2. IMS property discrepancy requiring reconciliation

The pinned IMS makefile sets product properties:
- `persist.vendor.ims_support=1`
- `persist.vendor.volte_support=1`
- `persist.dbg.volte_avail_ovr=1`
- `persist.dbg.vt_avail_ovr=1`
- `persist.dbg.wfc_avail_ovr=1`

The exact pinned camellia `vendor.prop` sets:
- `persist.vendor.ims_support=1`
- `persist.vendor.volte_support=1`
- `persist.vendor.mtk.volte.enable=1`
- `persist.vendor.mtk_wfc_support=1`
- `persist.vendor.viwifi_support=1`
- `persist.vendor.vonr_setting_support=1`
- **`persist.vendor.vilte_support=0`**

However, the comment in `vendor/mediatek/ims/ims.mk` says `persist.vendor.vilte_support=0` was removed from the product-property list because `vendor.prop` sets it to 1. That comment contradicts the actual pinned `vendor.prop`, which sets it to 0. Repository search finds the value in `vendor.prop`; the IMS makefile no longer sets a product override for it.

Decision:
- Do not change the property blindly.
- Record this as a stale-comment / feature-policy discrepancy.
- It may affect ViLTE/video calling, not by itself prove a VoLTE failure. The debug availability override only affects framework feature availability and is not evidence of successful IMS registration.
- Before changing it, compare the exact India stock property, the MTK IMS service's property consumers and the intended supported feature set. Jio VoLTE remains a mandatory hardware test.

## 3. India RSC

The exact India stock audit contains `vendor/etc/rsc/camelliain/ro.prop`. The pinned device tree's `configs/rsc/camelliain/ro.prop` matches the India regional profile:
- RAT list `N/Lf/Lt/W/G`
- MD1 support 22
- C2K disabled
- default network `32,32,32,32`
- `ro.vendor.mediatek.rsc_name=camelliain`
- system/vendor RSC paths ending in `camelliain`

The device makefile copies CN, Global, India and default RSC profiles into `/vendor/etc/rsc`. The user's read-only handset capture confirms `ro.boot.hwc=India`, SKU `camellia` and `ro.boot.rsc=camelliain`. This closes the identity/profile-file match, but the effective RSC selection after boot is still untested on the Android 16 build.

Important: stock's base vendor build.prop includes CN-oriented RAT/default-network values; do not treat those base properties as the selected India runtime profile. Preserve the separate India RSC file and verify the RSC service actually loads it.

## 4. Release gates

Before release:
1. Run VINTF compatibility checks on the fully synced Android 16 product (manifest/compatibility matrix and all shipped vendor HAL instances).
2. Build and inspect the final `ImsService` package, privapp allowlist, overlay idmap and effective MMTEL/RCS package selection.
3. Reconcile `persist.vendor.vilte_support` against exact India stock and the MTK IMS implementation; do not make an unsupported property change.
4. Verify effective `camelliain` RSC after boot, not just bootloader identity.
5. On an expendable exact M2103K19I: test SIM registration, IMS registration, VoLTE incoming/outgoing calls, SMS over IMS, data during calls, reboot, SIM swap, dual-SIM and 5G NSA/SA as supported by the carrier.

## 5. Current status

- Source manifest and MTK IMS product wiring: PRESENT / STATICALLY REVIEWED.
- India RSC profile and handset HWC/SKU/boot-RSC identity: MATCH.
- `persist.vendor.vilte_support` comment/value discrepancy: FOUND; NOT CHANGED.
- VINTF build validation: NOT RUN.
- Effective Android 16 RSC selection: NOT TESTED.
- Jio IMS/VoLTE/SMS/5G: NOT TESTED.
- Full Android 16 compile / flashable ZIP: NOT DONE.
- No donor Beryl radio, modem, vendor or firmware image is approved. No flash to the daily handset is authorized.
