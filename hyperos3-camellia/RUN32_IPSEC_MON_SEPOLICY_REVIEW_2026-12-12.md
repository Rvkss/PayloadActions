# India stock ipsec_mon target-policy review — 2026-12-12

## Scope

Follow-up to India stock firmware audit Run 31. This review compares the exact India stock audit metadata with the pinned Android 16 MediaTek vendor sepolicy source and the pinned camellia device-tree build wiring. It is static evidence only; no proprietary binary was copied and no device was changed.

## Verified evidence

1. Run 31 extracted the exact MIUI 14 V14.0.6.0.TKSINXM stock firmware (archive MD5 `940393ef3cb6e722b8953ad14247dc16`). The report artifact identifies:
   - `vendor/bin/ipsec_mon`, 45,824 bytes, SHA-256 `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f`.
   - `vendor/etc/init/ipsec_mon.rc`, 182 bytes, SHA-256 `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1`.
   - Neither path is present in the current `device-tree-proprietary-files.txt`.
2. The exact pinned MediaTek vendor sepolicy repository revision `b1c50f4903504168e7bd0e32b44c72d139d38d09` contains `base/vendor/ipsec_mon.te`. It defines the `ipsec_mon` domain and executable type, init daemon transition, XFRM netlink socket, key socket, network capabilities, UDP/netlink route access and vendor network property access.
3. The same pinned policy repository's `base/vendor/file_contexts` labels `/(vendor|system/vendor)/bin/ipsec_mon` as `u:object_r:ipsec_mon_exec:s0`.
4. Its `SEPolicy.mk` adds `base/vendor` to `BOARD_VENDOR_SEPOLICY_DIRS`. The pinned camellia `BoardConfig.mk` includes `device/mediatek/sepolicy_vndr/SEPolicy.mk`. Therefore the shared ipsec_mon policy source is wired into the target's vendor sepolicy build.
5. The stock Run 31 audit also finds the India stock `ipsec_mon` service in vendor sepolicy CIL, including XFRM/key-socket permissions. This is consistent with the source policy above.

## Decision

**Policy support is present in the pinned target source, but the daemon is not integrated.** This closes the earlier uncertainty about whether a target-side SELinux domain/file label exists. It does not prove that the daemon's binary, init service or runtime dependencies are ready.

- Do not add the binary or init file yet.
- Do not import ATCI binaries/services; they are diagnostic/factory interfaces and are intentionally excluded from production.
- Do not alter the existing MTK IMS APK/overlay or radio stack based on this static finding.
- Preserve India RSC and the eight India-specific connectivity firmware files.

## Remaining exact checks before any ipsec_mon addition

1. Obtain the exact 182-byte India stock `ipsec_mon.rc` contents and review service user, groups, capabilities, class, disabled/oneshot state, triggers and data-directory behavior.
2. Run ELF header and `DT_NEEDED` inspection on the exact India stock binary; resolve every dependency against the Android 16 camellia vendor namespace and ABI.
3. Verify the init service path, file label and compiled SELinux policy in the fully synced Android 16 source tree; check neverallow and policy-version compatibility.
4. Confirm whether the pinned MediaTek IMS implementation actually requires this daemon for the target configuration, rather than inferring necessity from stock presence.
5. Only if all static gates pass, add the two India-stock paths to the proprietary extraction manifest with verified source hashes, then build and test on an exact M2103K19I test device.
6. Validate Jio IMS registration, IPsec/XFRM state, VoLTE incoming/outgoing calls, SMS over IMS, reboot/SIM swap and 5G. Until then these remain NOT TESTED.

## Evidence limitations

The Run 31 artifact contains hashes, sizes, path metadata and selected text references; it does not contain the proprietary binary or the full init-file contents. No ELF dependency result for this binary is claimed here. The policy-source check is against the exact pinned public source revision, not a compiled Android 16 image.

## Release status

- India stock source provenance: PASS
- ipsec_mon source SELinux domain and file label: PRESENT IN PINNED TARGET SOURCE
- ipsec_mon binary/init manifest membership: ABSENT
- ipsec_mon ELF dependencies and init semantics: NOT YET VERIFIED
- IMS/IPsec runtime and Jio tests: NOT TESTED
- Flashable ZIP: NOT AUTHORIZED
