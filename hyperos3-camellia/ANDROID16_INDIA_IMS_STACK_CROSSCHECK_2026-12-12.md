# Android 16 camellia IMS stack cross-check against India stock

Date: 2026-12-12  
Scope: Static comparison of the pinned Android 16 device tree/vendor IMS integration and exact India MIUI V14.0.6.0.TKSINXM stock extraction. No binaries copied and no device test performed.

## Existing target-side IMS integration

The pinned camellia device tree already includes the MediaTek IMS integration:
- Pinned project: `cristidclxvi/android_vendor_mediatek_ims`, revision `32a265afc6a297b20e8c8a4c870133de0e188884`.
- Product package: `ImsService` from `proprietary/system/priv-app/ImsService/ImsService.apk`.
- Privileged permission allowlist for `com.mediatek.ims`.
- `TelephonyOverlayCamellia` selects `com.mediatek.ims` for both MMTEL and RCS.
- `ims.mk` intentionally drops the generic `mtk-ims` and `mtk-ims-telephony` overlays because the latter selects `com.android.service.ims` for RCS, which is not present in this Lineage build. Its own overlay keeps MMTEL/RCS on `com.mediatek.ims`.
- `vendor.prop` enables MediaTek IMS/VoLTE/WFC/ViWiFi/VoNR capability properties and currently sets `persist.vendor.vilte_support=0`.
- The pinned IMS makefile also sets `persist.dbg.volte_avail_ovr=1`, `persist.dbg.vt_avail_ovr=1` and `persist.dbg.wfc_avail_ovr=1`. These debug availability overrides can expose feature switches; they do not prove carrier provisioning or successful IMS registration.

## Exact India stock cross-check

The stock extraction confirms:
- `vendor/bin/ipsec_mon` exists (45,824 bytes; SHA-256 `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f`).
- `vendor/etc/init/ipsec_mon.rc` exists (182 bytes; SHA-256 `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1`).
- Neither path is in the current `device-tree-proprietary-files.txt`.
- The pinned MediaTek vendor sepolicy repository already has `base/vendor/ipsec_mon.te` and a file-context rule for `/(vendor|system/vendor)/bin/ipsec_mon`. The policy declares an init daemon domain and XFRM netlink, key socket, UDP, netlink route and network capabilities needed by the monitor.
- This is strong evidence that the target tree anticipated the daemon, but does not by itself prove the init rc is correct for Android 16 or that every DT_NEEDED dependency is present.

## ATCI / MDOTA disposition

- India stock contains `atcid`, `audiocmdservice_atci`, the ATCI HIDL library, init files, VINTF declaration, compatibility matrix and privileged permission references.
- The current tree's MediaTek sepolicy includes ATCI domains, types and socket labels, but the device-tree proprietary list does not include the stock ATCI binaries.
- No `vendor/etc/mdota` candidate was found in the exact India stock path audit. The separate fieldmar branch's large MDOTA/MCF list is based on a different stock context and must not be imported into India.
- ATCI is a modem diagnostic/factory command interface. Keep it out of the production port unless an explicitly controlled engineering need is established; never enable its autostart property as a default.

## Regional radio configuration

The pinned `configs/rsc/camelliain/ro.prop` is byte-for-byte semantically consistent with the extracted India vendor `camelliain/ro.prop`: RAT `N/Lf/Lt/W/G`, MD1 support 22, C2K disabled and default network `32,32,32,32`. Keep this India RSC profile. Runtime selection still needs confirmation from the handset's `ro.boot.rsc` and effective properties.

## Next gate for ipsec_mon

Run 32 adds a non-proprietary review artifact for ELF header/DT_NEEDED output and exact init service stanzas from India stock. After that:
1. Compare ELF class, machine and DT_NEEDED entries against the Android 16 target vendor library namespace.
2. Review the complete init service user/groups/capabilities/class/disabled/oneshot settings.
3. Verify the existing `ipsec_mon_exec` label and daemon policy compile in the pinned Android 16 sepolicy build.
4. Add only the two India-stock paths to the proprietary extraction list if the static dependency review closes; keep the binary sourced from the exact India stock archive.
5. Validate IMS registration, IPsec/XFRM state, Jio VoLTE incoming/outgoing calls, SMS over IMS, reboot/SIM swap and 5G on the exact M2103K19I.

## Decision

- MediaTek IMS APK/overlay integration: **PRESENT IN TARGET TREE; runtime not proven**
- India RSC: **MATCHES STOCK; runtime selection pending**
- `ipsec_mon`: **PRESENT IN INDIA STOCK + TARGET SELINUX POLICY; NOT YET IN PROPRIETARY LIST**
- ATCI: **HOLD / NOT FOR PRODUCTION**
- MDOTA: **NO CANDIDATE FOUND IN THIS INDIA STOCK AUDIT**
- Jio IMS/VoLTE/5G: **NOT TESTED**
- Flashable ZIP: **NOT AUTHORIZED**
