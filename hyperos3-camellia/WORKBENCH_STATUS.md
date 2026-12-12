# Workbench status

Updated: 2026-12-11

- Isolated work branch: `hyperos3-camellia-integration-workbench`, created from an earlier shared history with `hyperos3-camellia-port`; the two branches have since diverged. See `CHECKPOINT_2026-12-12_1109.md` before any consolidation.
- Workbench design, component integration gates, first-wave deeper static audit, guarded source orchestration and parallel CI validation are committed.
- CI run 11 passed all nine jobs: shell/XML/safety checks, 4GB patch applicability against the exact pinned device-tree revision, lunch target verification, AOSP 4GB profile existence, and all seven pinned source revisions. https://github.com/Rvkss/PayloadActions/actions/runs/48819288430
- The 4GB Dalvik patch was verified to apply cleanly to the pinned camellia device-tree revision. The AOSP 4096 profile is specifically documented for 4GB phones; the current 6144 profile is documented for 6GB phones. Runtime memory/zygote testing remains pending.
- All seven local-manifest commit pins have been checked against their public Git repositories.
- Five first-wave HyperOS apps now have deeper static dependency, native-library and permission review. None is approved for direct install/copy.
- All ten upstream camellia shared-project patches passed sequential apply-check/application in six disposable LineageOS 23.2 project worktrees. Six low-risk/device-justified patches were selected for the disposable source integration pass; four risky or mis-layered patches remain deferred. https://github.com/Rvkss/PayloadActions/actions/runs/48820099339
- The reusable integration script now applies the 4GB heap change plus the six selected shared fixes idempotently, after context checks. The disposable partial-sync workflow is currently syncing device and shared projects and applying the same six patches.
- India SKU deep review confirmed that upstream libinit already maps HWC=India + SKU=camellia to M2103K19I and has a camelliain RSC. The Global TKSMIXM build fingerprint remains unresolved and must not be guessed.
- The exact pinned device-tree and AOSP 4GB profile checks have both passed in CI run 11.
- Important source-review finding: synced device-tree defaults still identify Global M2103K19C and Global V14.0.6.0.TKSMIXM fingerprint. India libinit maps HWC=India + SKU=camellia to M2103K19I and has camelliain RSC, but the correct India product/build identity must be derived from the actual handset before changing defaults. Do not copy the Global fingerprint or invent an India fingerprint.
- No proprietary India blob extraction, actual framework/app merge, ROM compilation, boot test or hardware test has been completed. The successful sync is a partial source integration pass, not a complete ROM source tree.
- The current Actions runner and this execution environment are undersized for a full Android build. Full build still needs a qualified x86_64 Linux host with at least 64 GiB RAM and about 400 GiB free fast storage.
- GitHub integration exposes repository read/write, branch and file operations but no repository-creation operation. This is an isolated branch inside `Rvkss/PayloadActions`, not a separate standalone repository.
- A read-only ADB helper now captures India model/SKU, stock build, vendor fingerprint, hardware/RSC and boot-state properties without collecting serial numbers or changing partitions: `tools/capture-camellia-india-identity.sh`.
- Successful partial source integration run and artifact: https://github.com/Rvkss/PayloadActions/actions/runs/48820634112.
- The orchestration script intentionally stops rather than attempting a full source sync/build on an undersized host. It also requires proprietary blobs from the exact India M2103K19I stock firmware/device.


## 2026-12-12 integrated component gate
- Added `COMPONENT_SIGNER_PERMISSION_GATE_2026-12-12.md`, combining the latest extraction artifact's DEX, signer, permission and ELF evidence for Sound Recorder, Theme Manager, File Explorer, Gallery, WallpaperOS3, Settings, SystemUI, HyperOS Launcher and Security Center.
- The report keeps every donor component review-only or blocked; no APK/JAR/native library/permission/init/overlay copy is authorized.
- Target Settings and SystemUI donor counterparts have signer mismatches; 43 matched package variants in the full signer audit have zero certificate matches. The donor-only candidate apps verify against their own certificates but have no target package counterpart, so this is not platform-signature compatibility.
- Full source compilation, flashable ZIP and device tests remain not completed. Do not flash.


## 2026-12-12 verified follow-up

- ROM extraction workflow run **#88** completed successfully: https://github.com/Rvkss/PayloadActions/actions/runs/48914406783
- Artifact `camellia-rom-extraction-inventory` ID `16591055108` is 203,564,872 bytes, SHA-256 `2b45b66aa1990d791d0062ce4cc4e45d6cbcd4de833b833e6b458beef9e72657`. Unlike run #87, this artifact includes the 201,551,141-byte resource-only review ZIP plus its JSON manifest and the updated static audit inventory.
- Resource pack contains 739 files / 234,188,788 uncompressed bytes: 87 wallpaper images, 28 ringtones, 21 notification sounds, 9 alarms, 206 UI/system audio files, 58 font files and 330 theme preview/assets. All 739 paths, sizes and SHA-256 hashes were independently checked against the manifest: zero mismatches.
- The pack is review-only. No asset is yet licensed/approved, integrated into the target tree, installed or packaged for flashing.
- The device owner supplied read-only handset properties on 2026-12-12. They confirm M2103K19I, camellia, MT6833, HWC=India, SKU=camellia, boot RSC=camelliain and stock V14.0.6.0.TKSINXM. Product and vendor fingerprints are separately captured in `USER_DEVICE_INDIA_IDENTITY_CAPTURE_2026-12-12.md`; they must remain distinct.
- The handset HWC/SKU/RSC evidence now closes the previous bootloader-identity capture gap. Effective MediaTek RSC selection and Jio IMS/VoLTE/5G behavior remain hardware-test gates.
- Full 1,280-entry India proprietary source-path audit is recorded as 1,280/1,280 resolved; eight India connectivity firmware files differ from Global-derived upstream hashes and must remain India-specific.
- New detailed result: `HYPEROS3_RESOURCE_EXTRACTION_AND_INDIA_IDENTITY_RESULTS_2026-12-12.md`.
- Full Android 16 source sync, compile, boot test and India-device runtime validation are still incomplete. Existing GitHub Actions host is below the documented build gate (15 GiB RAM / 86 GiB free versus 64 GiB / 400 GiB). No flashable ZIP or Magisk module exists; no device flash is authorized.


## 2026-12-12 India radio capture and build-host planning

- Added `tools/capture-camellia-india-radio-state.sh`, a read-only ADB helper that prints a fixed allowlist of India RSC/MediaTek radio/IMS properties and Android service names only. It does not request IMEI, phone number, cell identity, dumpsys payloads, user files or partitions.
- Added shell syntax validation for this helper to the workbench CI. Run **48916474588** has passed static validation, exact 4GB patch applicability/lunch target checks, and six of seven pinned-source checks; the kernel repository pin check was still running at the last poll. Run: https://github.com/Rvkss/PayloadActions/actions/runs/48916474588
- Added `BUILD_HOST_OPTIONS_2026-12-12.md` documenting the current runner limitation, GitHub larger-runner eligibility/pricing, and a Google Cloud Mumbai VM alternative. This is planning only: no cloud VM or paid runner was provisioned, and no billing settings were changed.
- Full source sync/compile remains blocked until an appropriately sized x86_64 host is approved and available. Do not lower resource gates or treat static CI as a ROM build.


## 2026-12-12 correction — latest CI result (supersedes the earlier poll above)

- Latest branch head at this update: `9119399b52316bbc22bb8a43d9419230f38c0f72`.
- Workbench validation run **#55 / 48916547404** completed successfully. All eight jobs passed: static validation, exact device 4GB patch/lunch-target check, and all seven pinned source revision checks (including camellia kernel and kernel-modules).
- Run URL: https://github.com/Rvkss/PayloadActions/actions/runs/48916547404.
- Therefore the earlier note that one kernel pin was still running is superseded. This is a source/configuration validation only; it is not a full Android source sync, compile, ROM image, or device test.
- The current build remains intentionally gated on a qualified x86_64 Linux host (64 GiB RAM, at least 400 GiB fast free storage) and India-specific proprietary blob verification. No server was provisioned and no spending was authorized.
- Remaining no-cost work: finish donor-to-target framework/service dependency mapping; resolve Gallery native providers; audit India VINTF/IMS/RSC configuration against the exact target tree; prepare a minimal, reviewable integration plan. Any APK/JAR/native transplant remains blocked until signer, API, service, permission, SELinux and hardware dependencies are resolved.
- Release safety remains unchanged: no Beryl hardware partitions, no flashable package, no user-device flash, and no claim of Jio 5G/VoLTE compatibility until M2103K19I hardware testing passes.


## 2026-12-12 kernel regional configuration audit

- Added `KERNEL_SKU_DEFCONFIG_AUDIT_2026-12-12.md` after reading the pinned kernel and device-tree sources.
- Confirmed the current device tree selects `camellian_gl_defconfig` and uses a separately supplied stock DTB. The kernel tree also contains `camellian_in_eea_defconfig`, but no plain `camellian_in_defconfig` in the inspected defconfig inventory.
- A normalized Global-vs-India-EEA comparison found 13 option differences. Several Global entries are later LOS-specific filesystem/input changes; the India-EEA config enables appended-DTB generation, which conflicts with the current separate-prebuilt-DTB layout.
- Decision: retain the current Global-derived LOS config provisionally. Do not switch to the EEA config or change kernel options until exact TKSINXM-to-defconfig evidence and DTB layout are verified.
- No kernel configuration or boot image was modified. This audit is static only; kernel build and M2103K19I hardware test remain pending.


## 2026-12-12 Gallery and UI source review follow-up

- Downloaded and independently inspected the completed run 88 inventory artifact (ID 16591055108), including the nested 739-file resource-only pack and JSON SHA-256 manifest.
- Added `GALLERY_AND_RESOURCE_TRIAGE_2026-12-12.md`: donor Gallery has 37 unresolved MIUI framework API references (MiShare, Mirror, Mimotion, account/backup/theme/display APIs). The Gallery APK has one native library record with two unresolved dependency names (`libmialgo_utils.so`, `libxmi_slow_motion_mein.so`); no donor camera/ML binaries are approved.
- Added `SYSTEMUI_SETTINGS_RRO_SOURCE_REVIEW_2026-12-12.md`: successful UI source-review run 48935465974, artifact 16600067509. Exact Android 16 source resource names/types for the existing 7 SystemUI and 1 Settings overlay values were confirmed. The source review is static; overlay compile/idmap/runtime validation remains pending.
- The existing camellia static vendor RRO modules target `com.android.systemui` and `com.android.settings`; retain these base packages. Do not replace them with donor HyperOS APKs.
- Workbench branch now contains these two new reports. It remains divergent from `hyperos3-camellia-port`; compare shows 64 commits ahead / 116 behind after the report commits. Do not merge the branches blindly.
- UI source review is complete, but no overlay APK has been built and no HyperOS visual resources have been copied into the target.
- Full Android 16 source sync, full ROM compile, India Jio IMS/VoLTE/5G runtime validation and flashable ZIP remain incomplete. No flash to the daily handset is authorized.


## 2026-12-12 India IMS/VINTF follow-up

- Added `INDIA_IMS_VINTF_RSC_CROSSCHECK_2026-12-12.md` after reading the exact pinned camellia device manifest, product makefile, MediaTek IMS makefile, TelephonyOverlay and India stock RSC audit artifact.
- Source wiring includes Android radio HIDL 1.2/1.6 IMS AOSP slot instances, MTK RadioEx 3.0 IMS slots, the MTK video telephony HIDL, the `ImsService` product package, its privileged permission allowlist, and the device overlay selecting `com.mediatek.ims` for both MMTEL and RCS.
- Found a source comment/value mismatch: the pinned IMS makefile comment says `vendor.prop` sets `persist.vendor.vilte_support=1`, but the actual pinned `vendor.prop` sets it to `0`. This may affect ViLTE, not by itself VoLTE. It is documented and intentionally not changed pending exact India stock/property-consumer review.
- India RSC `camelliain` file matches the stock profile; the user's HWC=India/SKU=camellia/boot-RSC capture matches. Effective runtime RSC selection and Jio IMS/VoLTE/5G remain hardware gates.
- No product code or radio blobs were changed. No VINTF compile, ROM compile or device runtime test is claimed.


## 2026-12-12 HyperOS UI dependency map

- Added `HYPEROS3_UI_COMPONENT_DEPENDENCY_MAP_2026-12-12.md` using the recovered donor/target DEX and signer audit records.
- Confirmed target vs donor certificate SHA-256 mismatch for both SystemUI and Settings; the donor SystemUI plugin also depends on absent MIUI blur/theme/input/Mimotion APIs.
- Static missing target MIUI framework references: SystemUI 80, Settings 90, SystemUI plugin 37, Launcher 53, Theme Manager 23, WallpaperOS3 19. Gallery's separate 37-class / native dependency result is recorded in its own report.
- Safe direction remains: retain Lineage SystemUI/Settings, use source-built camellia RROs for carefully mapped visual changes, and evaluate static assets separately. Do not transplant donor framework JARs or whole UI APKs.
- This is a static dependency map, not a build or runtime proof. No donor component was copied and no ROM package was produced.
