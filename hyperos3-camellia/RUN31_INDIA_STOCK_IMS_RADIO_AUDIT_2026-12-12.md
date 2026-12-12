# India stock firmware and IMS/radio dependency audit — Run 31

Date: 2026-12-12  
Workflow: [Camellia India stock firmware audit #31](https://github.com/Rvkss/PayloadActions/actions/runs/48923442889)  
Source: exact India fastboot archive `V14.0.6.0.TKSINXM`; archive MD5 verified as `940393ef3cb6e722b8953ad14247dc16`.  
Method: read-only extraction of stock images and logical partitions; non-proprietary report artifact only. No proprietary binaries were added to GitHub or copied to the ROM.

## Result summary

- Exact India stock source extracted successfully; all workflow steps passed.
- Device-tree proprietary blob path coverage: **1,280 / 1,280 paths resolved (100%)**.
- Coverage counts: 1,268 present/unhashed, 4 resolved through regional aliases, 8 regional hash differences, 0 unresolved.
- The 8 hash differences are Bluetooth/Wi-Fi SOC2 firmware payloads (four BT RAM/MCU headers and four Wi-Fi RAM/code images). They must remain explicitly reviewed; do not silently rewrite expected pins.
- The report artifact includes hashes and paths only, not the proprietary binaries.

## India build identity and RSC profile

- Product fingerprint: `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`.
- Vendor fingerprint reports Android 12 base (`SP1A.210812.016`) with the same MIUI build label; system/product are Android 13. Vendor and system version split is therefore real and must be preserved/checked against the Android 16 target VINTF.
- Security patch: 2023-09-01.
- India region profile is `camelliain`, with `/system/etc/rsc/camelliain` and `/vendor/etc/rsc/camelliain`.
- India RSC properties include RAT `N/Lf/Lt/W/G`, MD1 support 22, C2K disabled, and default network `32,32,32,32`. The global vendor build.prop has different generic RAT/C2K values; the India RSC is the more specific regional profile and must not be replaced by China/global donor values.
- India audio parameter inventory includes full Speech/VoIP/VoIPv2 and VoW-related parameter XMLs. The target proprietary list already contains the `audio_param` and `audio_param_global` trees. Preserve them pending audio/IMS validation.

## IMS / IPsec / ATCI / MDOTA findings

The static audit found **19 candidate files/references**. Important paths:

| Candidate | India stock evidence | In target proprietary list? |
|---|---|---|
| `vendor/bin/ipsec_mon` | 45,824-byte daemon | No |
| `vendor/etc/init/ipsec_mon.rc` | Init service declaration for `ipsec_mon` | No |
| `vendor/bin/atcid` | 96,464-byte ATCI daemon | No |
| `vendor/bin/audiocmdservice_atci` | 58,920-byte ATCI audio daemon | No |
| `vendor/etc/init/atcid.rc` | Starts ATCI HIDL service; adb socket and opt-in autostart property | No |
| `vendor/etc/init/audiocmdservice_atci.rc` | Starts ATCI audio daemon | No |
| `vendor/lib64/vendor.mediatek.hardware.atci@1.0.so` | ATCI HIDL library | No |
| `vendor/etc/vintf/manifest.xml` | Declares `vendor.mediatek.hardware.atci@1.0::IAtcid/default` | No |
| `system/system/etc/vintf/compatibility_matrix.device.xml` | ATCI compatibility matrix entry | No |
| `system/system/etc/permissions/privapp-permissions-mediatek.xml` | Privapp permission entry for `com.mediatek.atci.service` | No |
| `vendor/etc/init/mtkrild.rc` | RIL init configuration references `rild-atci` socket | Yes |

Other candidates include MT6833 and meta init files, SELinux policy/mapping files and ATCI permission/service references. These are system integration contracts, not stand-alone binaries.

### Decision

1. **Do not add ATCI to the production port.** It is a modem diagnostic/factory interface with sockets, a HIDL service and privileged permissions; it is not a user feature and has a large security surface.
2. **Do not add `ipsec_mon` yet.** Its binary and init file exist in India stock but are absent from the current proprietary list. This is an important IMS/IPsec dependency candidate, not proof that the target is missing a required service. Trace the actual Lineage Android 16 MTK IMS stack and dependencies before adding anything.
3. The RIL init file is already in the device proprietary list; its ATCI socket reference alone does not justify enabling the ATCI service.
4. No candidate is copied. A follow-up pass still needs ELF DT_NEEDED/ABI inspection, full init stanza review, SELinux domain/file-label mapping, VINTF compatibility and runtime IMS registration tests.
5. Jio VoLTE, SMS over IMS, IPsec tunnel establishment and 5G service have **not** been tested on the physical M2103K19I. Do not claim they work based on static files.

## Release decision

- India source archive and stock partition extraction: **PASS**
- Proprietary path resolution: **100% paths resolved**
- Eight regional firmware hash differences: **REVIEW REQUIRED**
- India RSC identified: **PASS — preserve camelliain**
- IMS/IPsec/ATCI path discovery: **PASS — static only**
- IMS service compatibility on Android 16: **NOT PROVEN**
- Jio VoLTE/5G handset test: **NOT RUN**
- Automatic donor/stock binary copy: **DISABLED**
- Flashable ZIP: **NOT AUTHORIZED**

Artifact: `camellia-india-stock-firmware-audit` (workflow artifact ID 16594299410; contains reports, hashes and path metadata only).
