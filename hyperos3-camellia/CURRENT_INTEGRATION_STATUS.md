# HyperOS 3 camellia port — current integration status

Updated: 2026-12-11 (latest extraction run 82)

## Target and donor

- Target base: unofficial LineageOS 23.2 / Android 16 for camellia.
- HyperOS donor: Redmi Note 14 5G / beryl, HyperOS 3 Android 16, OS3.0.303.0.WOQINXM.
- Target and donor logical partitions have been extracted read-only in workflow run 48790898883.
- Donor hardware stack is not portable: Beryl is MT6855 / kernel 6.12 / PowerVR; camellia is MT6833 / kernel 4.14 / Mali-G57 MC2.
- Preserve camellia kernel, vendor, ODM, modem, firmware, DTBO, boot chain and hardware HALs. Never transplant Beryl hardware partitions.

## India stock source

- Exact source: MIUI 14 V14.0.6.0.TKSINXM fastboot archive.
- Archive MD5 verified: `940393ef3cb6e722b8953ad14247dc16`.
- The full upstream proprietary source list has 1,280 paths; the India stock audit resolved all 1,280 source paths. The earlier 1,277 count referred only to the vendor/product/odm subset.
- The three audio parameter regional aliases resolve to files under `vendor/etc/audio_param/`.
- Eight MediaTek Bluetooth/MCU/Wi-Fi firmware files differ from Global-derived upstream SHA-1 pins. The exact India bytes and SHA-1 values are recorded in the regional manifest; do not replace them with Global or Beryl files.
- India source manifest: `india-regional-blob-source-manifest.json` in the India stock audit artifact.
- Stock vendor RSC profile `camelliain/ro.prop` exists and specifies `N/Lf/Lt/W/G`, MD1 support 22, LTE enabled, C2K disabled and default network `32,32,32,32`. Runtime RSC selection is not yet verified.

## India SKU

The LineageOS camellia device tree has a runtime libinit row for:
- `ro.boot.hwc=India`
- `ro.boot.product.hardware.sku=camellia`
- Model `M2103K19I` / Redmi Note 10T 5G.

The actual boot properties on the user's handset still need runtime confirmation. The vendor fingerprint is Android 12 / SPL 2023-09-01 while product fingerprint is Android 13; preserve this partition distinction.

## HyperOS app/framework compatibility

Latest completed static DEX scan (run 48790898883):
- Target framework JARs: 45; donor framework JARs: 146.
- Target framework class definitions: 61,039; donor framework class definitions counted by this scan: 29,196. This is a scanner-specific class inventory, not a measure of total Android framework API surface.
- 133 donor APKs reference Xiaomi/MIUI-specific types.
- Five donor-only user-facing apps remain first-wave static-review candidates: Theme Manager, WallpaperOS3, Gallery, File Explorer, Sound Recorder.
- Missing donor framework classes in the target framework JAR set: Theme Manager 23, WallpaperOS3 19, Gallery 37, File Explorer 20, Sound Recorder 9.
- Examples: Sound Recorder references `MiuiAudioPlaybackRecorder`, `FeatureParser` and Xiaomi backup/account classes; Theme Manager references theme resource/customization and preloaded-app APIs; File Explorer references Xiaomi mirror and theme/account APIs; Gallery references MiShare binder interfaces; WallpaperOS3 references MiMotion binder interfaces and theme/backup APIs.
- The provider-JAR map attributes many missing classes to donor `miui-framework.jar`, `miui-services.jar`, `xiaomi-framework.jar` and `miuix.jar`. These JARs are coupled to services, binder APIs, permissions and SELinux policy; no wholesale transplant is approved.
- A dedicated static framework/service map now covers Settings (90 missing classes), SystemUI (80), launcher (53), plugin (37), Camera (126), Security Center (97), and five first-wave apps. It also identifies donor Joyose, MiAONServiceV, MiShare and MiSight service APKs and their requested privileged permissions. Exact service registration, signer and SELinux validation remain outstanding; none is approved for installation.
- Overlay/permission/init diff review: 77 donor-only RROs, 70 donor-only framework JARs, 57 donor-only permission XMLs and 56 donor-only init RC files. Beryl device overlays and all donor signing/SELinux/telephony/hardware init files are blocked from direct copying. A small visual-only RRO may be rebuilt only after target resource/overlayable matching.
- APK metadata parser now extracts manifest-declared activities, services, receivers, providers, exported flags, permissions, process names and authorities from binary AndroidManifest.xml. Unit tests for the new service/component parser pass in run 48794883602. Two extraction runs are regenerating full APK inventories with this richer metadata; service-name/signature follow-up waits for those artifacts.
- SystemUI, telephony, camera, Settings, Security Center and launcher remain blocked pending much broader framework/service compatibility work.
- No donor APK or framework JAR is approved for direct copying.

## Native library compatibility

Latest extraction inventories both partition ELF files and APK-embedded native libraries:
- Target: 2,356 partition ELF records + 12 APK-embedded libraries.
- Donor: 1,908 partition ELF records + 892 APK-embedded libraries.
- 900 donor records have at least one dependency name unresolved against target partitions or the same APK/ABI; 114 records have ELF machine mismatches. APEX contents, linker namespaces, VNDK and symbol versions are not resolved.
- First-wave APK embedded-library scan found no unresolved DT_NEEDED names in Sound Recorder, Theme Manager, File Explorer or WallpaperOS3; Gallery has two unresolved library names requiring provider tracing. This does not override the framework/API blockers above.
- See `HYPEROS3_NATIVE_ELF_DEPENDENCY_AUDIT_2026-12-11.md` for the complete findings and caveats.

## Tooling and build status

- Audit tooling tests passed in run 48790898877.
- Latest ROM extraction and inventory workflow 48790898883 completed successfully, including target/donor extraction, APK metadata, DEX dependency scan and ELF native scan.
- The GitHub-hosted runner has about 15 GiB RAM and 87 GiB free disk. The reproducible full Android 16 source build plan requires a 64-bit x86_64 Linux host with at least 64 GiB RAM and 400 GiB fast free storage.
- Full Android source sync/compile has not been started; the current runner is insufficient.
- A build-specific patch replacing the upstream 6 GB Dalvik profile with AOSP's 4 GB profile is prepared and documented. It has not yet been applied to a synced source tree or validated on-device.
- No framework merge, flashable ZIP, or device runtime test has been completed.
- Automatic donor copy remains disabled; flashable release gate remains BLOCKED.

## New work completed after the previous status snapshot (2026-12-11)

- Added `apk_permission_security_audit.py`: compares donor APK requested permissions against target/donor permission definitions and privapp allowlists; flags privileged/signature requests, target definition gaps, missing target allowlist entries and explicit denials. Added unit tests; the audit-tooling GitHub Actions runs passed.
- Wired the permission/privapp audit into the full extraction workflow and added its JSON report to the extraction artifact. The full extraction rerun is in progress; its report is not yet available.
- Pinned the Android 16 support repositories (MediaTek vendor sepolicy, MediaTek hardware and Xiaomi hardware) to exact LineageOS 23.2 commit SHAs in the source manifests. Also pinned the camellia device, kernel and kernel-modules projects in the local manifest to match the recorded immutable revisions.
- Added a source-manifest consistency test (XML validity, unique checkout paths and explicit revisions); GitHub Actions passed. The support-project pins are MediaTek sepolicy `b1c50f4903504168e7bd0e32b44c72d139d38d09`, MediaTek hardware `68f9be72a32bca66e7c63d69e9739b18f13c8b48` and Xiaomi hardware `942fd15e260a1fe75121038fe45c2f5bd0646be4`.
- Added an APK signer audit using Android `apksigner`: records certificate SHA-256 digests and v1/v2/v3 verification schemes, compares matching target/donor package variants and retains unverifiable APKs as failures. Its unit tests passed. The full extraction workflow now installs apksigner and includes the signer report in its artifact; this extraction rerun is still in progress.
- No APK/framework binaries have been copied and no device image has been changed.

## Next work

1. Map each missing first-wave app class to its donor provider JAR and the exact system service/binder API it expects.
2. Inspect raw APK manifests, signer/shared UID, permission protection levels, privapp allowlists, overlay targets and SELinux domains.
3. Trace Gallery's two unresolved native dependency names; do not borrow hardware libraries from Beryl.
4. Verify India SKU boot properties, system/vendor RSC selection, VINTF, IMS and Jio VoLTE/5G.
5. Apply and verify the 4 GB heap patch in the pinned source tree; validate memory behavior in a test build.
6. Obtain a build environment meeting the measured source-build requirements.
7. Only then stage a minimal, reviewable integration and build/test on M2103K19I.


## Parallel engineering update (2026-12-12)

- Parallel workstreams and exact-device/Jio validation checklist are recorded in `PARALLEL_ENGINEERING_WORKPLAN.md` and `M2103K19I_JIO_VALIDATION_CHECKLIST.md`.
- `FEATURE_INTEGRATION_TRIAGE.md` prioritizes static wallpaper/preview asset review, holds fonts/audio/icons for licensing and integration checks, blocks the first-wave donor APKs, gates donor overlays on manifest/resource/policy evidence, and prohibits donor hardware/native stack transplantation.
- The overlay workflow command was corrected in commit `d7f2ef3f10f9b138265592f0542a8e2121f2f8b4`. The corrected extraction run 93 is active at https://github.com/Rvkss/PayloadActions/actions/runs/48920964488; latest observed step was target/donor logical partition extraction. No run-93 artifact is available yet.
- The two audit-tooling checks after the new triage/workplan commits completed successfully. These validate the scripts and tests, not the ROM itself.
- The user's supplied runtime properties in the current project conversation include India HWC; the exact SKU/RSC effective radio state and Jio IMS/VoLTE/5G remain device validation gates. The checklist is explicitly NOT TESTED until actual handset logs exist.
- The 4 GB Dalvik heap patch remains a proposed source patch only; it has not been applied to a complete synced source tree or built. It must be tested for app reload/background retention under memory pressure before release.
- No source sync, full Android compile, donor component integration, flashable ZIP, flash, or boot test has completed. No donor hardware binary has been copied. Release gates remain closed.


## India kernel defconfig comparison (2026-12-12)

- Inspected the pinned kernel tree and compared the current `camellian_gl_defconfig` against the available `camellian_in_eea_defconfig`, `camellian_id_defconfig` and generic `camellian_defconfig`.
- No explicit `camellian_in_defconfig` was found in the enumerated config set. GL vs IN_EEA differs in 16 Kconfig entries, including ZRAM writeback, log buffer size, VOW dual-mic support, USB NCM and EROFS/appended-DTB options. GL vs ID differs in 15; GL vs generic differs in 39.
- Decision: do not change the GL defconfig based only on the India HWC. Exact India stock kernel config is not yet established. Compare `/proc/config.gz` or the exact stock boot image config before changing; test only on a spare exact-SKU device.
- Full evidence and limitations: `INDIA_SKU_KERNEL_DEFCONFIG_COMPARISON_2026-12-12.md`.


## Reproducible kernel config audit tooling (2026-12-12)

- Added `tools/kernel_defconfig_compare.py` and unit tests under `tools/tests/test_kernel_defconfig_compare.py`. The tool parses enabled, disabled and unset Kconfig symbols and emits an explicit non-approval JSON report.
- GitHub Actions checks completed successfully for the new tool and test (runs 48921611306 and 48921614911); the subsequent documentation/profile update check also completed successfully (run 48921661005).
- The tool does not run Kconfig, resolve dependencies/defaults, choose a config, or approve a kernel build/flash.
- The corrected ROM extraction run 93 remains active at the component inventory/comparison step; no artifact has been published yet.


## Run 93 extraction and second-wave integration update (2026-12-12; supersedes earlier "run 93 active" note above)

- Corrected ROM extraction workflow run 93 completed successfully. It downloaded and extracted the LineageOS 23.2 Android 16 camellia target and HyperOS 3 Android 16 beryl donor, extracted logical partitions read-only, generated APK metadata, permission/security, signer, DEX/API, ELF/native and overlay inventories, and uploaded the extraction artifact.
- Artifact inventory SHA-256: 6c33e2dc07db9e9da0e76aba8d9693d737efeaab9b13abd4860fb880d0f33e78. Artifact is temporary and expires 2026-12-26.
- Second-wave overlay review: target 47, donor 88; 11 relative paths overlap and 0/11 have identical SHA-256. Preserve all target camellia overlays; no donor overlay is approved for direct copy. Carrier, connectivity, beryl device, wallpaper-engine and UI overlays are individually held or require a target-native rebuild after resource/overlayable/signing/policy validation.
- First-wave APK component manifests parsed without metadata errors. Static component totals: Sound Recorder 67, Theme Manager 164, File Explorer 102, Gallery 212, WallpaperOS3 16. Exported component counts and unprotected exported entries are recorded in RUN93_SECOND_WAVE_COMPONENT_OVERLAY_AUDIT_2026-12-12.md. These are review signals, not vulnerability verdicts.
- Confirmed first-wave framework blockers: Sound Recorder 9, Theme Manager 23, File Explorer 20, Gallery 37 and WallpaperOS3 19 missing target framework types. Main missing APIs include Xiaomi audio/account/theme, Mirror, MiShare and MiMotion Binder interfaces.
- Gallery's embedded libvideo_extra_interpolator_mialgo.so has two unresolved dependency names (libmialgo_utils.so and libxmi_slow_motion_mein.so). No donor native libraries or frameworks are approved for copying.
- India radio evidence and outstanding gates remain as described above: exact India stock RSC/firmware must be preserved; ipsec_mon, MDOTA/ATCI and Jio IMS/VoLTE/5G require exact India-stock/on-device validation. No handset test is marked PASS.
- Reports: RUN93_PARALLEL_INTEGRATION_TRIAGE_2026-12-12.md and RUN93_SECOND_WAVE_COMPONENT_OVERLAY_AUDIT_2026-12-12.md.
- Audit tooling workflow run 211 (commit e26a8e6) completed successfully. Run 212 was triggered by the second-wave report commit and was queued at the latest status check; its result must be checked before treating this update's CI validation as complete.
- Build state is unchanged: full Android 16 source sync and compilation have not started; current hosted runner resources are insufficient. No flashable ZIP, donor integration build, device flash or runtime test has been completed. Release gate remains BLOCKED.


## Fail-closed release gate hardening (2026-12-12)

- Strengthened `tools/integration_release_gate.py` to schema v2. In addition to APK scan and India blob provenance checks, it now requires explicit true evidence for selected-component review, framework/service dependency resolution, signer/permission approval, overlay validation, native dependency resolution, completed reproducible build, exact-device boot test, and verified recovery/stock-restore path.
- Missing integration/device/build evidence is a hard BLOCKED result; static scan success and a populated Jio test claim alone cannot authorize a release. The gate still forbids automatic donor merge.
- Replaced the release-gate unit tests with four cases: missing evidence blocks, unresolved India blobs block, static scans alone block, and only a complete explicit evidence fixture passes.
- The first CI run after the gate-only commit failed because the test update had not yet landed; the follow-up run on the combined code+test commit passed. Verified Run 215, commit `967502c9da99d4417119c137d50baaa59f43472f`, all compile and test steps successful: https://github.com/Rvkss/PayloadActions/actions/runs/48923250929.
- This is tooling validation only. Actual integration, full source sync/build, M2103K19I boot, recovery restore and Jio IMS/VoLTE/5G tests remain NOT DONE; release gate remains BLOCKED.


## India IMS/modem audit tooling (2026-12-12)

- Added `tools/india_ims_radio_audit.py` to scan the exact India stock vendor/ODM/system partitions for `ipsec_mon`, MDOTA and ATCI-related paths, init/service references and SELinux file-context references. It records only paths, sizes, SHA-256 and selected reference lines; it does not export binary contents or copy files.
- Added unit tests for named daemon/init files, MDOTA directory paths, manifest membership and the hard `automatic_copy_allowed=false` policy. The initial test exposed that MDOTA can be represented by a directory path while its leaf file has a generic name; matching was corrected to inspect the full relative path. Follow-up audit tooling Run 220 passed: https://github.com/Rvkss/PayloadActions/actions/runs/48923475663.
- Wired the report into the India stock firmware audit workflow and its checksum/artifact list. Stock audit Run 31 is currently downloading the exact V14.0.6.0.TKSINXM archive; extraction and IMS/modem path results are pending: https://github.com/Rvkss/PayloadActions/actions/runs/48923442889.
- No `ipsec_mon`, MDOTA or ATCI binary has been added to the ROM. Init user/groups/capabilities, SELinux domain/labels, ELF dependencies and actual Jio IMS behavior remain unverified until the stock audit artifact and handset tests are available.


## Run 93 resource-only asset deep review (2026-12-12)

- Inspected the actual resource-review ZIP: 739 files / 234,188,788 bytes; 290 PNG, 127 JPG, 40 TTF, 18 OTF, 263 OGG and 1 MP3.
- Image headers: 417 raster images (278 PNG / 139 JPEG). SHA-256 analysis found 76 duplicate groups / 125 redundant extra paths, including icon aliases, theme preview thumbnails, audio variants and repeated wallpaper/editor assets.
- Path-based candidate buckets: 87 wallpaper-named, 108 theme-preview, 219 icon/launcher-named, 58 font-named and 267 audio-named paths. These are overlapping taxonomy buckets, not compatibility approvals.
- Wallpaper images are the lowest-coupling candidate for a future optional user-selectable resource package, but metadata, masks, editor references, licensing and device QA remain to be checked. Fonts/audio/icons remain held. Theme preview images do not supply the theme engine.
- Detailed report: `RUN93_RESOURCE_ONLY_ASSET_REVIEW_2026-12-12.md`. No resource was copied into the ROM.


## India stock firmware audit Run 31 — completed (2026-12-12)

- Exact India MIUI V14.0.6.0.TKSINXM archive downloaded, MD5 verified and stock logical partitions extracted read-only. Run 31 completed successfully: https://github.com/Rvkss/PayloadActions/actions/runs/48923442889.
- Device-tree proprietary path coverage is 1,280/1,280 (100%), with 0 unresolved; counts are 1,268 present/unhashed, 4 regional aliases and 8 regional hash differences. All eight differences are Bluetooth/Wi-Fi SOC2 firmware images and remain review-only.
- Confirmed India RSC profile `camelliain`, RAT `N/Lf/Lt/W/G`, MD1 support 22, C2K disabled and India default network property. Preserve this regional configuration; do not substitute beryl or another region's RSC.
- Identified 19 IMS/IPsec/ATCI/MDOTA candidate paths/references. `vendor/bin/ipsec_mon` and its init rc exist in India stock but are not in the current proprietary list. ATCI daemon, audio daemon, HIDL library, VINTF declarations and permission entries also exist but are not in the list; `vendor/etc/init/mtkrild.rc` is already listed and references an ATCI socket.
- Decision: do not transplant ATCI; do not add ipsec_mon until Android 16 target IMS stack, ELF dependencies, init, SELinux and VINTF are traced. Jio VoLTE/IMS/5G remains untested on the physical phone.
- Detailed report: `RUN31_INDIA_STOCK_IMS_RADIO_AUDIT_2026-12-12.md`. Artifact ID 16594299410 contains only reports/metadata, not proprietary binaries.


## Android 16 IMS stack cross-check (2026-12-12)

- The pinned Android 16 target already includes MediaTek ImsService, a privileged permission allowlist and a camellia overlay assigning both MMTEL and RCS to `com.mediatek.ims`. The generic MTK IMS RROs are intentionally omitted because their RCS package points to a non-existent `com.android.service.ims` package in this Lineage build.
- Target vendor properties advertise IMS/VoLTE/WFC/ViWiFi/VoNR and set ViLTE support off. The IMS makefile also sets debug availability overrides; those flags are not proof of carrier provisioning or network registration.
- Pinned MediaTek sepolicy already defines `ipsec_mon` domain rules and the vendor file-context mapping. Exact India stock confirms the daemon and init rc exist, but neither is in the current proprietary list. Await Run 32's ELF DT_NEEDED and exact init-stanza report before adding the two paths.
- India stock audit found no MDOTA path; do not import the unrelated fieldmar branch's MCF files. ATCI is present in stock and sepolicy but stays excluded from production.
- Detailed report: `ANDROID16_INDIA_IMS_STACK_CROSSCHECK_2026-12-12.md`.


## Android 16 patch preflight — completed (2026-12-12)

- Added a GitHub Actions preflight that checks the pinned camellia device-tree commit and runs `git apply --check` for all 10 shared LineageOS patches against shallow `lineage-23.2` clones.
- Result: 10/10 patches PASS, 0 conflicts across Wi-Fi (3), Bluetooth (3), LiveDisplay (1), hardware interfaces (1), frameworks/av (1) and FMRadio (1). Exact device-tree SHA verified: `b66891910372565684035903164a1aadb916cd69`.
- Workflow: https://github.com/Rvkss/PayloadActions/actions/runs/48924416155. Detailed report: `SOURCE_PATCH_PREFLIGHT_2026-12-12.md`.
- This is patch applicability only, not full repo sync or compilation. The external Lineage project branch tips still need to be pinned to the exact synced revisions before a reproducible build.


## Release gate v3 radio/source hardening (2026-12-12)

- Added five additional mandatory release evidence gates: India RSC runtime selection, IMS/IPsec dependency closure, source patches applying to exact pinned revisions, validated 4 GB memory profile, and explicit resolution of the eight India Wi-Fi/Bluetooth firmware hash differences.
- Updated the positive fixture so only complete explicit evidence can pass. CI Run 233 passed (49 tests): https://github.com/Rvkss/PayloadActions/actions/runs/48924675865. Run 232 was the expected intermediate code-only commit before the test fixture update and failed one positive fixture; the combined code+test commit passed.
- This does not change the current release state: all newly added evidence gates remain blocked until actual integration/build/device tests exist.


## Focused India ipsec_mon policy follow-up (2026-12-12)

- Reviewed the Run 31 India stock artifact and the exact pinned MediaTek vendor sepolicy source.
- The pinned target source already contains the `ipsec_mon` SELinux domain rules and `/(vendor|system/vendor)/bin/ipsec_mon` file-context label. The camellia BoardConfig includes the shared MediaTek `SEPolicy.mk`, which adds `base/vendor` to the vendor sepolicy build.
- The exact India stock `vendor/bin/ipsec_mon` binary and `vendor/etc/init/ipsec_mon.rc` remain absent from the proprietary extraction list. Their hashes and sizes are documented in `RUN32_IPSEC_MON_SEPOLICY_REVIEW_2026-12-12.md`.
- This closes the source-policy/file-label question only. Binary DT_NEEDED dependencies and the exact init stanza remain unverified because Run 31's retained artifact did not contain the additional ELF/init text report.
- Added a focused, text-only stock review workflow at `.github/workflows/camellia-ipsec-stock-review.yml`; it downloads the verified India stock archive, extracts vendor, and records ELF metadata, init stanza and policy references without uploading proprietary binaries. The workflow file is present on `main` and `hyperos3-camellia-port`; no run result has yet been confirmed.
- Do not add `ipsec_mon` to the proprietary list until its exact dependencies, init semantics, target policy compilation and actual IMS requirement are proven. ATCI remains excluded. Jio IMS/VoLTE/5G remains NOT TESTED.
- Branches `hyperos3-camellia-port` and `hyperos3-camellia-integration-workbench` are diverged (60 commits unique to port and 63 unique to workbench at the last comparison). They have not been merged; compare and reconcile selectively before treating either as a single complete history.


## Run 31 India ipsec_mon ELF/init artifact correction — 2026-12-12

- Correction to the earlier status above: completed Run 31 artifact ID 16595500893 already contains `india-ims-elf-init-review.txt` and `india-ims-radio-dependency-audit.json`. The artifact was downloaded and inspected; a second extraction is not required for these facts.
- Exact India stock `vendor/bin/ipsec_mon`: AArch64 Android 31 PIE, 45,824 bytes, SHA-256 `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f`. DT_NEEDED: `libcutils.so`, `liblog.so`, `libforkexecwrap.so`, `libifcutils_mtk.so`, `libc++.so`, `libc.so`, `libm.so`, `libdl.so`.
- Exact init service `vendor/etc/init/ipsec_mon.rc`: class `main`, user `system`, groups `net_admin net_raw system misc`, capabilities `NET_ADMIN NET_RAW`; 182 bytes, SHA-256 `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1`.
- These are static source facts only. Android 16 target linker namespace closure (especially MediaTek libraries), full init lifecycle, compiled target sepolicy and actual IMS/ePDG need remain unverified. Do not add the daemon or init rc to the proprietary list yet.
- Correction: the India stock audit contains MDOTA configuration paths. Their presence does not prove target need; no automatic import. ATCI remains excluded.
- Focused workflow Run 32 (ID 48926229963) was already in progress before this artifact was inspected; it may complete, but Run 31 remains the authoritative evidence and no repeated extraction should be started after it.
- Detailed report: `RUN31_INDIA_IPSEC_MON_ELF_INIT_REVIEW_2026-12-12.md`.


## Focused India ipsec_mon stock review Run 32 — completed (2026-12-12)

- Run 32 (ID 48926229963) completed successfully. It independently downloaded and MD5-verified the exact India MIUI V14.0.6.0.TKSINXM firmware, extracted vendor read-only, captured the ipsec_mon ELF DT_NEEDED list, exact init stanza and stock vendor SELinux references, and uploaded a text-only artifact (ID 16595444882; 11,075 bytes). No proprietary binary was uploaded.
- Result matches the Run 31 artifact: AArch64 Android 31 PIE; DT_NEEDED `libcutils.so`, `liblog.so`, `libforkexecwrap.so`, `libifcutils_mtk.so`, `libc++.so`, `libc.so`, `libm.so`, `libdl.so`. Init service is class main, user system, groups net_admin/net_raw/system/misc, capabilities NET_ADMIN/NET_RAW.
- Run 32 confirms the static India-stock facts, not Android 16 integration readiness. Linker namespace closure, full init lifecycle, compiled target policy, selected IMS/ePDG requirement and Jio runtime tests remain outstanding. Do not add ipsec_mon yet.
- The audit tooling validation runs for the latest documentation commits passed (Runs 48926874314, 48926881781 and 48926925130). These validate audit scripts/docs, not ROM integration or build.
- No further India stock extraction is needed unless source firmware or audit logic changes.


## Run 94 continuation update — 2026-12-12

- Current integration branch: `hyperos3-camellia-integration-carryforward`; checkpoint/report: `CHECKPOINT_2026-12-12_CARRYFORWARD.md` and `RUN94_INDIA_BLOB_SELECTOR_PRODUCT_PREFLIGHT_2026-12-12.md`.
- Exact upstream product/lunch preflight passed: run 48939126500. The only declared userdebug lunch target is `lineage_camellia-bp4a-userdebug`; the 4GB Dalvik patch applies to pinned device tree revision b66891910372565684035903164a1aadb916cd69. Product makefile still identifies Global M2103K19C/TKSMIXM; India identity is not fixed.
- India proprietary list preflight passed: run 48939450262. Exactly 1,280 entries are derived from the pinned upstream Global list with only 8 audited India connectivity firmware SHA1 overrides and 3 audio source/destination remaps. Guarded selector patch compiles and only opts in when `CAMELLIA_INDIA_BLOBS=1`.
- extract-utils is now pinned to `44e3b07397a339c2721c637e40cb73159c78ad46`; source confirms output root `vendor/xiaomi/camellia/proprietary` and required selector APIs.
- Hardened `tools/camellia-integration.sh`: exact proprietary output path required; 1,280-entry list validated before selector application; all 8 regional firmware hashes checked before build; generic `vendor/xiaomi` acceptance removed; extract-utils revision asserted.
- Static integration bundle run 48939600244 passed, including shell syntax, both patch formats, seven pinned manifest extensions, India blob gates, and identifier-minimal read-only capture helpers.
- Partial source sync run 48939566441 is still IN_PROGRESS at this status update, syncing the newly pinned extract-utils project with the selected Android 16 sources. Do not duplicate; inspect its artifact after completion.
- None of this is a full Android 16 source sync, ROM compile, flashable ZIP, handset test, or flash. Exact India blob extraction has not run. Build remains blocked by host capacity (at least 64 GiB RAM and 400 GiB free disk required).


## Follow-up verification — AOSP heap source and extraction output path
- Exact product/4GB preflight was extended and passed: run 48939736751, job 150521512076. It confirmed the pinned LineageOS 23.2 branch contains `phone-xhdpi-4096-dalvik-heap.mk` with the 4GB profile values (heap growth limit 192m; heap size 512m).
- Reviewed pinned extract-utils source `44e3b07397a339c2721c637e40cb73159c78ad46`: `ExtractUtilsModule("camellia","xiaomi")` resolves vendor path `vendor/xiaomi/camellia`, and the default proprietary subpath is `proprietary`. This confirms the verifier/build gate root `vendor/xiaomi/camellia/proprietary` matches extract-utils path construction.
- Partial source sync run 48939566441 remains IN_PROGRESS at this update; selected project sync has not completed, so no artifact or six-patch result is yet available.


## Regional firmware cross-consistency CI — 2026-12-12
- India manifest preflight extended with an AST-based cross-check between the eight SHA1 overrides in the proprietary-list validator and the eight expected hashes in the post-extraction firmware verifier.
- Run 48939797783, job 150521710246 — SUCCESS. All 8 path/hash pairs matched exactly; the 1,280-entry derivation, selector patch, pinned extract-utils API and Python compile checks also passed.
- Partial source sync run 48939566441 remains IN_PROGRESS at this checkpoint; source project sync has not yet completed. No new partial-source artifact is available.


## Latest carry-forward update — 2026-12-12 (Run 95)
- India product variant candidate `lineage_camellia_in` is carried into the active branch; it sets M2103K19I and stock `camellia_in_global` product mod-device while removing the Global TKSMIXM product overrides.
- No vendor fingerprint is hardcoded. Runtime capture and stock vendor partition audit disagree (`Redmi/camellia_in/camellia` vs `Redmi/camellia/camellia`, both TKSINXM Android 12); `INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md` is BLOCKED and the build script refuses to build until resolved and then checks generated vendor/build.prop.
- Carry-forward bundle CI run 48940705421 SUCCESS. Separate integrated-branch disposable product/4GB preflight run 48940744506 SUCCESS.
- India manifest/hash preflight 48939797783 SUCCESS; exact product/4GB preflight 48939736751 SUCCESS.
- Current selected-project source sync run 48940705447 was IN PROGRESS at report time. It includes pinned extract-utils and India product patch; do not claim success until its jobs/artifact are inspected.
- No full Android build, proprietary blob extraction, ZIP, flash or handset runtime validation has occurred. Standard runner capacity remains below the project build gate.


## Run 96 — per-partition identity capture expansion — 2026-12-12
- Expanded both ADB and on-device Termux read-only identity capture helpers to request `ro.product.build.fingerprint`, `ro.product.vendor.build.fingerprint`, `ro.product.mod_device`, `ro.system.build.fingerprint`, `ro.system_ext.build.fingerprint`, `ro.odm.build.fingerprint` and `ro.odm.build.security_patch`, in addition to existing model/HWC/SKU/RSC/product/vendor values. No serial, IMEI, IMSI, ICCID, account or personal file data is requested.
- Repaired the static validation workflow after a malformed intermediate edit. The malformed workflow run `48940883849` had no jobs and failed at workflow parsing; corrected workflow commit `531cd0f143a9ba90fa2fa955194b51b8ab31f27c` then passed run `48940931880`, job `150525462823` — SUCCESS. All shell/patch syntax, manifest checks, product/fingerprint safety gates, India blob/hash gates, capture privacy checks and upstream patch source checks passed.
- Integrated branch workbench run `48940744506`, job `150524829909` — SUCCESS; 4GB and India product patch application checks passed in the disposable device-tree checkout.
- Carry-forward partial selected-project source sync run `48940705447` remained IN_PROGRESS at the latest poll. It has not produced an artifact yet; its sync step is still active. Do not mark it complete until job/artifact results are inspected.
- The vendor fingerprint conflict remains BLOCKED; the new helper captures both `ro.vendor.build.fingerprint` and `ro.product.vendor.build.fingerprint` so the next device capture can resolve runtime-vs-stock partition identity without guessing.
