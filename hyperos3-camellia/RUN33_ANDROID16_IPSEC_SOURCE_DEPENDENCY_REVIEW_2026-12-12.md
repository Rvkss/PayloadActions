# Run 33 — Android 16 ipsec_mon source dependency review

Date: 2026-12-12  
Workflow: `.github/workflows/camellia-android16-ipsec-dependency-review.yml`  
Run: 48927808347 — SUCCESS  
Artifact: `camellia-android16-ipsec-dependency-review`, ID 16595844234, SHA-256 `6421972ab40d0c28906558557678c3fa894f9adce51c64366402145c16aa42c3`  
Mode: source-only static review; no proprietary binary was downloaded, copied or uploaded.

## Pinned source revisions inspected

- device/xiaomi/camellia: `b66891910372565684035903164a1aadb916cd69`
- device/mediatek/sepolicy_vndr: `b1c50f4903504168e7bd0e32b44c72d139d38d09`
- hardware/mediatek: `68f9be72a32bca66e7c63d69e9739b18f13c8b48`
- vendor/mediatek/ims: `32a265afc6a297b20e8c8a4c870133de0e188884`
- system/core: `eb2de7321317226bbc1951382b3171fa59bb4d1d`
- system/sepolicy: `885cc500f6078a766d1f6def5ce4c06c55841773`
- system/linkerconfig: `12743643593c9f13784ed30424db2ea09a7bc65f`
- bionic: `ff9fe01e7e1e81febaf32b15fa561aec480a112c`
- frameworks/native: `ac70bee677d41be737bfffb380a2a5b6e290324f`

## Material finding — two MediaTek DT_NEEDED providers already declared

India stock `vendor/bin/ipsec_mon` has these eight DT_NEEDED names:
`libcutils.so`, `liblog.so`, `libforkexecwrap.so`, `libifcutils_mtk.so`, `libc++.so`, `libc.so`, `libm.so`, `libdl.so`.

The pinned camellia device-tree proprietary list already declares:
- `vendor/lib64/libforkexecwrap.so`
- `vendor/lib64/libifcutils_mtk.so`

The India stock audit resolved 1,280/1,280 proprietary paths. Therefore these two exact vendor library paths are already covered by the existing India stock extraction/provenance process; no new donor library or extra manifest entry is justified. This closes the *path declaration/source coverage* question, not runtime loading.

## IMS / XFRM and SELinux evidence

- Pinned MediaTek vendor sepolicy contains `ipsec_mon.te`, the `ipsec_mon_exec` file context, XFRM netlink permissions, key socket access, network capabilities and access to `ims_ipsec_data_file`.
- Related policy domains include `wo_epdg_client`, `wo_ipsec`, `epdg_wod`, `volte_stack`, `rcs_volte_stack`, `mtkrild` and `netutils_wrapper`.
- The source grep did not find an explicit `ipsec_mon` consumer/declaration in the pinned `vendor/mediatek/ims` makefile/source or camellia rootdir service files. This absence is not proof that the daemon is unnecessary: the stock vendor init rc and other proprietary IMS/ePDG components may provide the runtime relationship.
- Camellia init imports connectivity, modem and project init files from `init.mt6833.rc`; the India stock daemon's own rc remains outside the current proprietary list.

## Additional init lifecycle review — Run 34 follow-up

A second successful run (48927913704; artifact ID 16595149966, SHA-256 `6e5e08a9e7e13b0b30791e3335be719e8622163935b9d276c0ea86d0e56f5a22`) extended the pinned source scan into Android `system/core/init`.

- Android 16 init source parses `/vendor/etc/init` as a configuration directory (init.cpp around the directory parse path; init README documents the vendor init directory).
- The target root init sequence includes `class_start main`.
- India stock `ipsec_mon.rc` declares service class `main`, with no `disabled` or `oneshot` modifier and no explicit property trigger in that file.
- The camellia device tree scan found no second `service ipsec_mon` declaration or property-trigger duplicate in the checked rootdir files.

**Static lifecycle conclusion:** if the exact India `ipsec_mon.rc` is installed under `/vendor/etc/init/`, Android init's directory parsing and `class_start main` sequence indicate it will be loaded and started with the main service class. This closes the source-level auto-import/class-start question; it does not prove a successful boot, correct runtime permissions, or that the daemon is needed by this chosen IMS/ePDG configuration.

## Decision

Do not add `vendor/bin/ipsec_mon` or `vendor/etc/init/ipsec_mon.rc` yet. The two MediaTek-specific shared-library paths are already declared and India-stock-resolved, but these remaining gates are open:

1. Verify Android init's vendor rc discovery/import behavior and effective `class main` start lifecycle, including duplicate service/property-trigger checks in the complete target tree.
2. Prove whether the selected India MTK IMS/ePDG configuration requires this daemon, using the exact stock init and related service references rather than policy presence alone.
3. Generate/check the actual Android 16 vendor linker namespace and resolve all eight dependencies, symbols and versions for the executable.
4. Compile the complete target vendor SELinux policy and check neverallow/policy-version errors.
5. Only after the above, decide whether to add the two India-stock files with exact hashes; then build and test IMS/IPsec/VoLTE/5G on M2103K19I with Jio.

## Safety status

- No Beryl binary imported.
- No India proprietary binary copied into the repo.
- No kernel/vendor/modem/RSC changes.
- No ROM build, flashable ZIP, flash or handset runtime test.
- Release gate remains BLOCKED.
