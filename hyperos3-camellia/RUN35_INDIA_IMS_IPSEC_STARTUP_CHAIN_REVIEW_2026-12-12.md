# Run 35 — India IMS/IPsec startup-chain evidence review

Date: 2026-12-12  
Source artifact: India stock firmware audit Run 31, artifact 16595500893; focused Run 32 report artifact 16595444882.  
Scope: read-only re-analysis of already extracted audit outputs. No firmware re-extraction and no binary transplant.

## Evidence reviewed

- Exact India firmware: MIUI 14 V14.0.6.0.TKSINXM; archive MD5 `940393ef3cb6e722b8953ad14247dc16`.
- Existing audit indexes 167 IMS/radio-related candidate paths and compares them with the 1,280-path camellia proprietary manifest.
- `vendor/bin/ipsec_mon` is present in India stock, SHA-256 `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f`; it is not currently in the target proprietary manifest.
- `vendor/etc/init/ipsec_mon.rc` is present, SHA-256 `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1`; it is also not in the manifest.
- The service stanza is `service ipsec_mon /vendor/bin/ipsec_mon`, class `main`, user `system`, groups `net_admin net_raw system misc`, capabilities `NET_ADMIN NET_RAW`.
- `vendor/etc/init/mtkrild.rc` is already in the manifest (SHA-256 `422252e76e4cbe0029837be0c6a95dcf63b66f6247cc403e31c03ec5a5fe0b72`) and its recorded reference is the `rild-atci` socket. That socket is ATCI diagnostic plumbing, not evidence of an ipsec_mon consumer.
- Stock vendor SELinux CIL contains `ipsec_mon`, `ipsec_mon_exec`, `ims_ipsec_data_file`, XFRM/key-socket/network-capability permissions, and an allow rule permitting `netutils_wrapper` to use the daemon's route/XFRM netlink sockets.
- The focused stock review also records related ePDG/IMS domain names in the stock policy, including `wo_epdg_client`, `wo_ipsec`, `rcs_volte_stack` and `volte_clientapi_ua`.

## What the current evidence establishes

1. The daemon and its init rc are genuine India-stock components with exact hashes and a known service stanza.
2. Stock policy is tailored for an IPsec monitor handling XFRM, keys and network state. The netutils_wrapper-to-ipsec_mon policy relationship is concrete evidence of a runtime interaction boundary.
3. The currently retained audit output does **not** provide a direct init/service call chain from the selected MTK IMS/ePDG services to `ipsec_mon`. The candidate index is based on keyword/reference scanning; absence of a matching line is not proof that no dynamic/native consumer exists.
4. No decision to import the daemon can be made from policy references alone. The Android 16 target linker namespace, exact library symbols/versions, compiled sepolicy and exact-device Jio IMS behavior remain open.

## Decision and next parallel gates

- Keep `ipsec_mon` and its rc out of the proprietary manifest for now; keep ATCI excluded.
- In the parallel Android 16 source workflow, inspect target API/provider ownership and linkerconfig generator inputs. This remains source review, not generated namespace output.
- Next stock-side gate should inspect the exact India `netutils_wrapper`, ePDG/IMS service init files and any service/property/socket references in the existing Run 31 extracted index/artifact. Do not re-extract the firmware.
- Before import: prove whether the chosen IMS/ePDG path needs the daemon; resolve all eight DT_NEEDED dependencies in the generated vendor namespace; compile vendor sepolicy and pass neverallow; then test Jio SIM registration, VoLTE, IPsec/IMS and 5G on M2103K19I.

## Safety status

No proprietary files copied. No kernel/vendor/modem/RSC changes. No ROM build, flashable ZIP, flash or runtime PASS. Release gate remains BLOCKED.
