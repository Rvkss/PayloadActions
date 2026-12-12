# India stock ipsec_mon ELF and init review — 2026-12-12

## Source and provenance
- Exact source: India MIUI 14 V14.0.6.0.TKSINXM fastboot firmware.
- Audit: GitHub Actions Run 31, ID 48924247964, successful.
- Artifact: camellia-india-stock-firmware-audit, ID 16595500893, SHA-256 digest: ecb061e3a286a04383c5f5f3fda97284d1a9487d244a17f1ed1a804b8b67ab7d.
- The artifact was inspected directly. It includes india-ims-elf-init-review.txt and india-ims-radio-dependency-audit.json. It contains text metadata only, not proprietary binary payloads.

## ipsec_mon ELF
- Path: vendor/bin/ipsec_mon
- Size: 45,824 bytes
- SHA-256: fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f
- ELF: 64-bit AArch64 PIE executable, Android 31, dynamically linked via /system/bin/linker64.
- DT_NEEDED: libcutils.so, liblog.so, libforkexecwrap.so, libifcutils_mtk.so, libc++.so, libc.so, libm.so, libdl.so.
- This proves dependency names, not presence/visibility in the Android 16 target vendor linker namespace. The two MediaTek-specific libraries and namespace visibility still require exact target-tree resolution.

## Exact India init service
Path: vendor/etc/init/ipsec_mon.rc
- Size: 182 bytes
- SHA-256: 6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1
- Service stanza:
  - service ipsec_mon /vendor/bin/ipsec_mon
  - class main
  - user system
  - groups net_admin net_raw system misc
  - capabilities NET_ADMIN NET_RAW
- The extracted rc has no disabled/oneshot modifier and no explicit trigger in this file. Do not infer effective start timing without reviewing imported init files and the target init lifecycle.

## Related stock findings
- ATCI daemon/service and its HIDL interface exist in stock, with diagnostic/factory sockets and property-triggered startup. They remain excluded from production.
- The stock RIL init declares an rild-atci socket. This is not a reason to import the separate ATCI diagnostic service.
- MDOTA configuration files are present in this exact India stock audit. Their relevance to target IMS/RIL configuration has not been established. Do not import them automatically.
- The stock dependency audit reports 167 candidate files/references. Among named vendor-side daemon/init candidates, vendor/etc/init/mtkrild.rc is already in the current proprietary manifest; ipsec_mon, its rc, ATCI files and MDOTA entries are absent.

## Target policy cross-check
- The pinned Android 16 MediaTek vendor sepolicy source already contains ipsec_mon domain rules and the vendor executable file-context label, and the camellia build includes the shared SEPolicy.mk.
- This is source-policy evidence only. A fully synced target policy compile and neverallow check have not been run.

## Decision
Do not add ipsec_mon or its init rc to the proprietary manifest yet. The binary and init service are statically characterized, but that is not sufficient to authorize integration.

Remaining gates:
1. Resolve all eight DT_NEEDED entries against exact Android 16 camellia system/vendor linker namespaces, especially libforkexecwrap.so and libifcutils_mtk.so.
2. Verify imported init files, class main startup semantics, duplicate service declarations and property triggers in the full target tree.
3. Compile exact target vendor sepolicy and check neverallow/policy-version results.
4. Confirm from pinned MediaTek IMS source whether this daemon is actually required by the selected IMS/ePDG configuration.
5. Only then add exact India stock paths and hashes, build, and test on M2103K19I.

## Validation state
- India stock archive verification and read-only extraction: PASS.
- ELF architecture and DT_NEEDED capture: PASS (static metadata).
- Exact init stanza capture: PASS.
- Target source domain/file label: PRESENT.
- Android 16 target linker-namespace closure: NOT VERIFIED.
- Full target init integration and policy compile: NOT DONE.
- Jio IMS/IPsec/VoLTE/5G runtime: NOT TESTED.
- ROM build/flash: NOT DONE; release gate remains BLOCKED.
