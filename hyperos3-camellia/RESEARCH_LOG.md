# HyperOS 3 for Redmi Note 10T 5G (camellia) — Research Log

Updated: 2026-12-11

## Goal
Build a reproducible, flashable HyperOS 3 custom ROM for Redmi Note 10T 5G India (M2103K19I, camellia). Preserve the camellia-specific kernel, vendor, modem, firmware, HALs, device tree and proprietary blobs. This is a carefully integrated system build, not a cross-device full-ROM transplant.

## Key decision
**Primary build target: Android 16 / LineageOS 23.2 base + Android 16 HyperOS 3 donor.**
This keeps the platform/API generation aligned and uses the more mature Android 16 camellia tree. Keep Android 17 as a parallel research track only; do not mix Android 16 donor framework into Android 17 system blindly.

## Device research — camellia
- Device tree: https://github.com/cristidclxvi/android_device_xiaomi_camellia
  - Android 16 branch: `lineage-23.2`
  - Android 17 branch: `lineage-24.0`
- The tree explicitly lists M2103K19I as Redmi Note 10T 5G / camellia, but maintainer says India SKU has not been personally tested. Do not equate device-tree model inclusion with proven India-SKU validation.
- Android 16 tree status claims boot, telephony, 5G, mobile data, SMS, VoLTE, Wi-Fi 2.4/5 GHz, Bluetooth, GPS, FM, cameras, audio, sensors, fingerprint, IR, 90 Hz, touch, hotspot and 32-bit app support. These are upstream maintainer claims; validate on this exact M2103K19I and Jio SIM.
- Related kernel repository: https://github.com/cristidclxvi/android_kernel_xiaomi_camellia (branch `lineage-23.2`, kernel 4.14.357-openela).
- Related connectivity modules: https://github.com/cristidclxvi/android_kernel_modules_xiaomi_camellia (branch `lineage-23.2`). Wi-Fi, Bluetooth, GPS, FM and WMT/FEM modules are built from source.
- MediaTek IMS is required for VoLTE. Device-tree manifest pins `cristidclxvi/android_vendor_mediatek_ims` at `32a265afc6a297b20e8c8a4c870133de0e188884`; do not float this prebuilt APK/signature dependency.
- Device-tree build instructions require vendor blobs extracted from MIUI 14 V14.0.6.0, application of the tree patches, then `lunch lineage_camellia-bp4a-userdebug` and `mka bacon`.
- User's current known stock build is `V14.0.6.0.TKSINXM`; upstream blob extraction instructions name V14.0.6.0 without proving regional SKU equivalence. Compare blob lists and hashes against the user's India firmware before selecting blobs.
- The LineageOS 23.2 install guide says no separate recovery partition: recovery is in boot.img. It explicitly warns against TWRP/OrangeFox on this build. This matters because the user's prior OrangeFox/PBRP touch problems do not make those recoveries suitable for this ROM.
- Never relock bootloader on test-key build. Prepare stock fastboot restore and recovery path before any device flash.

### Partition and boot-layout facts from the Android 16 BoardConfig
- The camellia BoardConfig defines an A/B layout for boot, product, system, system_ext, vbmeta, vbmeta_system, vbmeta_vendor and vendor.
- Declared boot partition size: 67,108,864 bytes (64 MiB); dtbo: 8,388,608 bytes (8 MiB).
- Declared super partition size: 9,126,805,504 bytes; dynamic partitions are system, system_ext, vendor and product.
- The device tree says recovery is inside boot.img; there is no separate recovery partition. Do not build an installer that assumes one.
- These are source-tree build declarations and must be cross-checked against the exact stock partition table / fastboot getvar output before any flash. The user's currently reported active slot suffix is _b; installer logic must correctly support A/B slot switching.

## New Android 17 finding — keep as alternate, not current base
- A newer LineageOS 24.0 Android 17 release for camellia was published 2026-12-10: https://github.com/cristidclxvi/android_device_xiaomi_camellia/releases
- Release tag: `24.0-20261210`; device tree commit `7c14673`, kernel commit `6c9a9f966a08`, connectivity modules commit `edb6d7d`; kernel 4.14.357.
- Release notes say this replaces the 20261208 test build and has had an update and clean-install test, but the maintainer's actual test handset is M2103K19C, not M2103K19I.
- It carries Android 17 adaptations, including a Linux 5.10 BPF subsystem backport on top of 4.14. The earlier test release documented a fresh-install modem certificate-folder issue and untested areas (headphone jack, FM, IR, fast charge, GPS, DRM, long idle drain, dual SIM, and Note 10T variant).
- The 24.0 manifest/build script are not yet published in the release notes. Thus Android 17 is not yet the best reproducible primary base.
- Revisit Android 17 only after locating an Android 17 HyperOS donor or proving a clean framework adaptation path and obtaining a reproducible source manifest.

## HyperOS donor research
- Selected donor family: Redmi Note 14 5G / POCO M7 Pro 5G India, codename `beryl`. It is different hardware/SoC from camellia.
- Previously configured donor: `OS3.0.302.0.WOQINXM`, Android 16, fastboot archive MD5 `b5254451312583db4d80a560c3272c59`.
- Newer verified India donor found: `OS3.0.303.0.WOQINXM`, Android 16.
  - Fastboot filename: `beryl_in_global_images_OS3.0.303.0.WOQINXM_20261020.0000.00_16.0_in_d01576a00f.tgz`
  - Size: 7.8 GB
  - MD5: `d01576a00fce56df137f5bb6e24a164f`
  - Recovery filename: `beryl_in_global-ota_full-OS3.0.303.0.WOQINXM-user-16.0-ec2e1f86e6.zip`
  - Size: 5.9 GB
  - MD5: `ec2e1f86e6513e25a040d09e48f88f8f`
  - Source metadata: https://xmfirmwareupdater.com/hyperos/beryl/stable/OS3.0.303.0.WOQINXM/
- Finish/record the currently running 3.0.302 extraction attempt, then switch the next donor acquisition to 3.0.303 and verify its complete MD5 before using it as the primary donor. Retain .302 only if a comparison is useful; don't waste runner storage keeping both archives after inventory/analysis.
- Donor hardware partitions are prohibited for transplant: boot, vendor, odm, vendor_boot, dtbo, modem, firmware, kernel, device-specific HALs, radio and camera stacks. Use beryl only as a source of candidate HyperOS framework/apps/resources/configs after compatibility analysis.
- Candidate partitions to inspect, not automatically copy: system, system_ext, product, and relevant odm/system overlays only where dependencies resolve. Compare package manifests, SDK level, ABI, shared libraries, priv-app allowlists, permissions, signatures, overlays, init services, VINTF, SELinux domains, property dependencies and framework APIs.

## Research beyond the two ROMs
1. Audit earlier camellia trees and ROM forks (including dm700-devs, crDroid and prior Lineage trees) for stable fixes, sepolicy, power HAL, init scripts, overlays, firmware choices and regression history.
2. Pin exact revisions for device tree, kernel, connectivity modules, IMS and required build tools; do not use moving branch heads in a release build.
3. Inspect official beryl package metadata and partition layout. Extract only for analysis; never run donor flash scripts.
4. Compare HyperOS apps/resources with AOSP/Lineage equivalents. Prefer modular integration (system app / product app / overlay) over replacing core framework jars or system_server.
5. For every candidate component, create a dependency record: source partition/path, package name/version, target SDK, ABI, required shared libraries, signature/privilege requirements, framework API references, services, permissions, SELinux needs, overlay targets, and test result.
6. Prefer HyperOS visual/resource features first (wallpapers, icons, fonts, sounds, boot animation, compatible launcher/system apps and overlays); treat framework services, Settings, SystemUI, Control Center and security/power stacks as high-risk integration requiring source/API-level proof.
7. Preserve AOSP/Lineage core services and camellia HAL/vendor stack unless a specific proven compatibility patch requires otherwise.
8. Build validation: zip integrity, image filesystem checks, dynamic partition sizes, AVB/vbmeta metadata, recovery updater behavior, boot image layout, file contexts, sepolicy compilation, privileged permission allowlists, dex/oat handling, signing, OTA payload and rollback.

## Device test matrix — M2103K19I + Jio
- First boot, setup wizard, encryption/decryption, reboot and recovery entry.
- SIM detection, network registration, 2G/3G/4G/5G, carrier aggregation, Jio VoLTE IMS registration, incoming/outgoing calls, SMS, mobile data, dual SIM.
- Main/front camera, photo/video, flash, focus, camera switching, microphone and video audio.
- Wi-Fi 2.4/5 GHz, reconnect, hotspot and tethered DNS; Bluetooth pairing, calls and AAC audio.
- Fingerprint, proximity/light/accelerometer/gyroscope/compass, GPS, IR, FM, display 90 Hz, touch, auto-brightness.
- Charging, thermal throttling, battery idle drain, memory pressure (4 GB RAM), zRAM/LMKD, app compatibility, DRM, Widevine, banking apps/root state, SELinux enforcing, OTA and restore to stock.
- Mark every item PASS / FAIL / NOT TESTED with logs. Never claim untested items work.

## Build strategy and storage reality
- Use GitHub Actions/cloud runner for staged ROM extraction, static analysis, repacking and reproducible build jobs; save only essential artifacts between jobs.
- 90 GB free / 15 GB RAM / 4 vCPU can support staged image-level work, but is not a comfortable full AOSP source sync + clean compile budget. Do not promise a from-source full build until disk and RAM requirements are measured.
- Keep immutable source archives/checksums and final scripts; delete temporary extracted trees only after required analysis outputs and backup archives are safely uploaded.
- A build script is not itself proof of a bootable ROM. Require a successful build, image validation and real-device testing.

## Release gates
- No donor hardware firmware/kernel/vendor/HAL replacement.
- No release build until partition layout and image sizes are validated against camellia.
- No "working" claim for M2103K19I/Jio until tested on that exact phone and SIM.
- Keep original stock firmware, target base, donor archives, checksums and build scripts until final ROM passes validation.
- Produce a reproducible build script, source manifest with pinned revisions, audit reports, flashable ZIP, SHA-256, install/rollback instructions and test report.


## 2026-12-11 — deeper archive / partition analysis pipeline
- The current target download is the verified LineageOS 23.2 Android 16 camellia ZIP (expected SHA-256 recorded above). The donor selected for the active pipeline is the India HyperOS 3 beryl OS3.0.303.0.WOQINXM fastboot archive (expected MD5 recorded above).
- Important distinction: downloading and extracting the outer ZIP/TGZ is only archive extraction. It is not yet the same as extracting the Android filesystems inside `payload.bin` or `super.img`.
- Added a second analysis stage to `.github/workflows/camellia-rom-download-extract.yml`:
  1. verify/download `lucky-arch`;
  2. extract target OTA payload partition images using `payload-dumper-go` when the target ZIP contains `payload.bin`;
  3. list and extract donor logical partitions from `super.img`;
  4. extract EROFS filesystems read-only for `system`, `system_ext`, `product`, `vendor`, and `odm` where present;
  5. inventory APK, JAR, overlay, permission XML, native library and init RC paths, sizes and bounded SHA-256 hashes;
  6. produce donor-only paths and same-path hash-difference triage reports. These are leads for manual dependency analysis, not automatic compatibility approvals.
- Workflow commit: `daebfd6d5b1383527a709d34e14c0dd2d8d9a1aa`; run: https://github.com/Rvkss/PayloadActions/actions/runs/48761314063
- At the time of this note, that deeper extraction run has started but has not completed. No filesystem inventory report is available yet.
- Tooling references: payload-dumper-go supports OTA ZIP/payload extraction and hash verification (https://github.com/ssut/payload-dumper-go); AOSP dynamic partition documentation explains logical partitions grouped in `super.img` (https://source.android.com/docs/core/ota/dynamic_partitions/implement).
- Donor partition extraction is for inspection only. No donor flash script is run, and no beryl boot/vendor/odm/modem/firmware/HAL image is eligible for camellia flashing.


## 2026-12-11 — additional camellia donor-tree and IMS cross-checks
- Located another public camellian device-tree snapshot: `mishpro-programm/aosp-camellian-device-tree`, commit `a7720c746e100aaa11b0e1da6f39d4fcfc054b7d`. Its README identifies its source as MIUI 14.0.5 TKSRUXM (Russia), and its proprietary list is explicitly labelled unpinned blobs from that release. This is useful as a cross-reference for MT6833 hardware components, not as the blob source for this user's M2103K19I / TKSINXM phone. Do not import its files or blob hashes without exact India-stock comparison.
- The alternate tree's proprietary list exposes extensive MT6833 camera, audio, Bluetooth, and other vendor dependencies. This reinforces the rule that the donor beryl hardware stack must not replace camellia's hardware-specific stack.
- Found a public getprop snapshot for model M2103K19PG showing `persist.vendor.mtk.volte.enable=1`, `persist.vendor.mtk.vilte.enable=0`, and `persist.vendor.mtk.viwifi.enable=0`. This is a different SKU suffix from the user's M2103K19I and is not proof of Jio behavior. Treat ViLTE-disabled as an A/B test candidate only, not a default property change. Search did not locate an independently verified public M2103K19I/Jio IMS property dump.
- HyperOS donor metadata independently lists the selected India beryl OS3.0.303.0.WOQINXM release as Android 16, with both fastboot and recovery packages. The currently configured pipeline uses the fastboot TGZ because it exposes the full super image and firmware inventory; the recovery ZIP remains a fallback for system payload analysis only.
- Active extraction workflow status was rechecked: target Lineage ZIP download succeeded; donor TGZ acquisition is still running; extraction and inventory stages remain pending. No APK/framework comparison artifact exists yet. This is a download bottleneck, not a ROM build.


## 2026-12-11 — extraction failure diagnosis and workflow hardening
- The first deeper extraction attempt downloaded both source archives and successfully unpacked the donor dynamic partitions. The failure occurred when filesystem extraction ran from inside each destination directory but passed a relative image path such as `donor-logical/system_ext_a.img`; after changing directory, that relative path no longer resolved. The EROFS tool therefore reported that the image could not be opened. This was a workflow path-resolution bug, not evidence of an incompatible donor partition.
- Corrected `extract_fs()` to canonicalize input image paths with `realpath` before any directory change, and canonicalize sparse-converted raw image paths as well. This makes both EROFS and ext filesystem extraction independent of the current working directory.
- Hardened the payload-dumper binary lookup by grouping the `find` name alternatives and requiring a regular file, avoiding accidental selection of a directory named `payload-dumper`.
- Added the donor `mi_ext` logical partition to the read-only extraction loop. This partition can contain Xiaomi-specific extensions and must be inventoried as a donor userspace source; it is not automatically approved for porting.
- Workflow file commits: `0bf20a1655dd0f22ab453aa3575779f5f686278b` (absolute image paths) and `60e02023c91c9e4693f7aa05b81c1850478321a6` (tool lookup hardening and mi_ext coverage).
- The GitHub connector did not expose a workflow-dispatch action, and no push-triggered run was returned for these commits. Therefore the corrected extraction has not yet been re-executed and no component inventory artifact is claimed. Next verification is to run the workflow and confirm non-empty target/donor filesystem trees before trusting any APK or framework comparison.


## 2026-12-11 — APK dependency metadata tooling
- Added `tools/apk_static_metadata.py` to turn `aapt dump badging` and `aapt dump permissions` output into structured per-APK records: package name, version, min/target SDK, requested permissions, shared-library declarations and native ABI declarations. Tool records explicitly mark signing certificate, shared UID, privileged allowlist, framework API compatibility, native dependency resolution and runtime behavior as unproven.
- Added unit tests for package/SDK/permission/native ABI parsing and permission deduplication. Test import path was corrected so the test can be run from the tests directory or discovery runner.
- Updated the extraction workflow to checkout the audit scripts and emit separate target/donor APK metadata JSON files alongside the original raw aapt output. The script path is explicitly rooted at `GITHUB_WORKSPACE` because the analysis step changes directory into the temporary ROM work directory.
- Commits: `3f5ba54` (parser), `6478f5e` (tests), `4479509` (test import path), `3c61f50` and `adcc2ac` (workflow integration/path correction).
- This is static metadata only. It does not validate signatures, Xiaomi framework APIs, privileged permission allowlists, SELinux, native linker dependencies or runtime compatibility. No APK is approved for copying or installation by this report.


## 2026-12-11 — extraction command validation
- Rechecked the EROFS extraction syntax against the current erofs-utils manual: the workflow now passes the destination explicitly as `fsck.erofs --extract="$dest" "$raw"`, rather than relying on implicit current-directory behavior. Reference: https://manpages.ubuntu.com/manpages/noble/man1/fsck.erofs.1.html
- Rechecked lucky-arch v1.1.0 usage against its upstream README. The configured `-l "$SUPER"` listing and `-v -o donor-logical "$SUPER"` extraction forms match the documented CLI. Reference: https://github.com/soe1hom-arch/lucky-arch
- Added hard failure for unsupported filesystem images and checks that both target and donor extracted trees contain files before inventory generation. This prevents an empty/partial tree from being presented as a valid comparison.
- Added the APK parser unit-test discovery step to the workflow and corrected both target and donor parser invocations to use the checked-out script's absolute workspace path.
- Ran the parser's two unit tests locally in the available execution environment: both passed. This validates the parser's tested text parsing only; it does not validate aapt against the actual ROM APKs or the remote GitHub workflow.
- Workflow commits: `d1080904d6e58455587ef5fd0d5659d52faae619` (validation, tests and path corrections), `e3b705fbd6b3577abed595a97abcbee0f8fdb12c` (explicit EROFS extraction destination).
- GitHub returned no Actions run for the latest commit. Extraction of the real target/donor archives therefore remains unverified; no ROM build or flashable package is claimed.


## 2026-12-11 — APK package-level comparison
- Added `tools/compare_apk_metadata.py` to compare extracted target and donor APK reports by package name. It records target-only/donor-only packages, matched version and SDK fields, permission additions/removals, shared-library declarations, native ABI declarations, and duplicate package-name variants.
- Integrated the report into the extraction workflow as `apk-package-comparison.json` and included it in the uploaded artifact.
- Added tests for donor-only package detection, permission deltas, version differences, and duplicate package variants.
- Ran the combined APK metadata parser/comparator test suite locally: 4 tests passed. These are unit tests on synthetic metadata; actual ROM APKs have not yet been extracted or scanned.
- Commits: `443b2ab033f76b00fbff08f807e3b16515b76cb2` (comparison tool), `eee8deb1adcdfc1dfe04e75c0ba43ae08a10d39f` (tests), `165d7c5785daa5619956a333ac40a557ddd8dd65` (workflow integration).
- The report is deliberately a triage aid only. Package-name matches and metadata deltas do not prove that an APK can be installed on camellia; signatures, framework dependencies, privileged permissions, SELinux, native linkage and runtime behavior remain separate gates.


## 2026-12-11 — Android platform integration constraints (AOSP documentation review)
- AOSP partition architecture documentation confirms that `system_ext` contains system resources and proprietary modules extending the common system image, while `product` can be independently updated only when its interfaces to other system partitions have stable ABIs. Therefore, donor APK/overlay presence in `product` or `system_ext` is not sufficient evidence of portability; package/framework ABI dependencies still need to be checked. Reference: https://source.android.com/docs/core/architecture/partitions
- Android Runtime Resource Overlays (RROs) on Android 11+ should use `OverlayConfig` for mutability, default state and priority. Overlays targeting a package with declared `overlayable` resources must target the named overlayable group and only resources exposed by it. An overlay without a target's overlayable declaration generally needs to be preinstalled on the system image or signed with the target's signature. This makes overlays a safer *candidate class* than framework replacement, but each donor overlay still needs target-resource and policy validation. Reference: https://source.android.com/docs/core/runtime/rros
- Android 16 CDD requires SELinux global enforcing mode, all domains enforcing, and preservation of upstream `neverallow` rules. Do not solve a donor-app/service denial by switching the ROM to permissive or weakening broad policy. Any required policy addition must be narrowly justified and compile against Android 16 neverallows. Reference: https://source.android.com/docs/compatibility/16/android-16-cdd
- AOSP dynamic-partition documentation describes `super.img` as a container for logical partition images and metadata; the outer archive and logical partition extraction are separate stages. Our inventory pipeline must retain the exact partition names and metadata and must not treat the donor's super layout as a target flash layout. Reference: https://source.android.com/docs/core/ota/dynamic_partitions/implement
- GSI documentation reinforces that a generic system image does not include OEM customizations and can differ in UI workflows and newer hardware-feature interactions; device Treble/VNDK compatibility must be checked rather than inferred from Android version alone. This supports using the known camellia device tree/vendor stack as the hardware base instead of assuming a generic or beryl system will operate the device. Reference: https://developer.android.com/topic/generic-system-image
- Practical integration order remains: (1) wallpaper/fonts/sounds/icons/boot animation; (2) independently packaged apps after package/signature/SDK/shared-library/permission checks; (3) RROs after overlayable-resource and OverlayConfig validation; (4) Settings/SystemUI/Control Center only after framework API, service, permission, SELinux, and native dependency mapping; (5) do not transplant core framework jars, system_server, vendor, modem, kernel or hardware HALs from beryl.
- These are platform-level constraints from AOSP documentation, not evidence that any specific HyperOS 3 donor component has passed camellia compatibility testing. Actual ROM extraction and per-component analysis remain required.


## 2026-12-11 — fresh Android 16 / MediaTek / memory research
- Reviewed the public Android 16 MediaTek IMS common package. Its README claims AOSP 16 compatibility and says it is intended for vendor stacks at VNDK S or newer, while also warning that IMS/VoLTE depends on correct carrier and modem configuration and that ViLTE may or may not work. This is not proof that it fits camellia's Android 13-era India vendor blobs or Jio. Keep the pinned camellia IMS implementation as the baseline; compare vendor VNDK level, APK signing/permissions, RIL bindings, overlays and modem dependencies before considering replacement. Reference: https://github.com/xiaomi-mediatek-devs/android_vendor_mediatek_ims
- Android 16 CDD explicitly requires SELinux global enforcing mode, every domain enforcing, and retention of upstream neverallow rules. This confirms that donor integration cannot be “fixed” by permissive SELinux. Reference: https://source.android.com/docs/compatibility/16/android-16-cdd
- Android's memory troubleshooting guide documents userspace lmkd and kernel OOM evidence in logcat/dmesg, and explains ZRAM's role in compressing inactive anonymous memory. For our 4 GB target, capture actual lmkd/OOM/ZRAM behavior and app-retention baselines before tuning; avoid arbitrary RAM-booster properties. Reference: https://developer.android.com/topic/performance/memory/guide/system-wide-memory
- AOSP system memory budgets describe cgroup memory.high limits as a way to reclaim cold process memory, but applicability depends on kernel/cgroup support and platform integration. Linux 4.14 compatibility must be checked before using any such mechanism; do not assume Android 16 examples automatically work on this kernel. Reference: https://source.android.com/docs/core/perf/system-memory-budgets
- LineageOS 23.2 build-system changes include sandboxed Soong genrules and changed partition staging behavior. Any future device-tree/vendor build customizations must declare genrule inputs explicitly and must not rely on stale partition staging contents. Reference: https://github.com/LineageOS/android_build/blob/lineage-23.2/Changes.md
- The active extraction workflow advanced: target and donor archive downloads and outer archive extraction completed; target payload and donor logical filesystem extraction is currently running. No APK inventory or filesystem comparison is available until that step and later reporting steps complete.


## 2026-12-11 — upstream camellia release and install-guide revalidation
- Re-read the pinned LineageOS 23.2 release notes and installation guide. The maintainer explicitly lists M2103K19I (India) as untested; the guide says one build carries the variant hardware drivers and selects panel/touch/fingerprint/camera combinations from hardware IDs, but expected compatibility is not a test result. This strengthens the India-SKU test gate rather than removing it. Reference: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-23.2/docs/INSTALL.md
- The same guide requires MIUI 14 Android 13 V14.0.x firmware and notes that vendor blobs originate from V14.0.6.0; mismatched TEE/SCP can manifest as lockscreen, fingerprint or DRM faults. Preserve the exact India TKSINXM firmware provenance and audit these partitions/hashes before a device build.
- The guide confirms recovery has no touch input and uses volume/power, and explicitly warns not to use TWRP/OrangeFox for this install path. Do not spend effort making a touch recovery the install prerequisite.
- The device-tree manifest documents why the pinned MediaTek IMS APK is essential: it binds the modem's IRadio/imsAospSlot instances; without it there is no bound ImsService and calls may fall back to GSM. Preserve the exact pinned IMS package unless a verified replacement is proven. Reference: https://github.com/cristidclxvi/android_device_xiaomi_camellia
- AOSP partition docs confirm that product partition independence depends on stable ABIs across system partitions; therefore donor product APKs cannot be copied based solely on their path. Check framework/native ABI and shared-library dependencies. Reference: https://source.android.com/docs/core/architecture/partitions
- AOSP RRO docs recommend OverlayConfig for Android 11+ overlay mutability, defaults and priority. Any HyperOS donor overlay candidate must target exposed overlayable resources and have a valid policy/signature; no overlay is approved by filename alone. Reference: https://source.android.com/docs/core/runtime/rros
- The active GitHub Actions job has completed donor download and outer archive extraction and is working on target payload plus donor logical filesystem extraction. The APK and path/hash comparison stages remain pending.


## 2026-12-11 — official Android build-host requirements and realistic build plan
- Current AOSP setup requirements page specifies a 64-bit x86 Linux host, at least 400 GB free disk (250 GB source checkout + 150 GB build output) and 64 GB RAM for current Android development. This is a conservative official baseline, not a claim that every device build absolutely requires those exact resources; it shows why our small GitHub Actions extraction runner is suitable for audits but not a dependable full clean Android 16 compile. Reference: https://source.android.com/docs/setup/start/requirements
- AOSP documentation also requires a supported 64-bit Linux environment and standard build dependencies including Git, Repo, Java/toolchains, Make and Python. The eventual build worker must be x86_64 Linux; Android phone/Termux is not a practical substitute for a full platform build host. Reference: https://source.android.com/docs/setup/start
- Build plan decision: keep GitHub Actions for bounded tasks (ROM download, checksums, unpacking, static metadata, unit tests, image/zip validation, reproducible scripts); reserve a dedicated Linux x86_64 machine/cloud VM with sufficient disk/RAM for repo sync and full mka bacon. Before provisioning a large host, finish donor/target inventory and estimate exact source/output storage from the pinned manifest.
- Current extraction workflow: target and donor filesystem extraction succeeded; APK metadata parser unit tests succeeded; component inventory/comparison report generation is now running. No full Android source checkout or device build has been started.


## 2026-12-11 — Run 24 completed: first real target/donor filesystem inventory
- GitHub Actions run 24 completed successfully: https://github.com/Rvkss/PayloadActions/actions/runs/48772118144. Artifact `camellia-rom-extraction-inventory` (ID `16516444747`) was downloaded and inspected; its SHA-256 is `949ff2a9945e8831ab5eaa6e6e20ffbdc76b3f6b8f44c0ecd9125833b703cd1d`.
- Verified target LineageOS 23.2 ZIP SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af` and donor beryl OS3.0.303.0.WOQINXM fastboot archive MD5 `d01576a00fce56df137f5bb6e24a164f`. Both logical filesystem sets were extracted and inventoried read-only.
- Donor super contains product 3.1 GB, system 928.9 MB, system_ext 961.3 MB, vendor 2.1 GB, mi_ext 574.1 MB, vendor_dlkm 15.4 MB, system_dlkm 7.7 MB and odm_dlkm 340 KB. These sizes/layout belong to beryl only; never use them as camellia partition sizing.
- First-pass counts: target/donor APK paths 159/310; framework JARs 45/76; permission XML 115/146; native libraries 2,347/6,046; init RC/config files 165/214. Donor-only counts and hash differences are recorded in `RUN24_FIRST_INVENTORY_FINDINGS.md`.
- APK scan remains incomplete: target 56 parsed / 103 errors; donor 247 parsed / 63 errors. Only two package names matched in the incomplete report (CarrierConfig and MediaTek IMS), so package overlap cannot yet be assessed. Many aapt failures emit useful package metadata before failing on resource-table/manifest decoding; the parser currently discards that partial output. Some donor mi_ext APK paths are reported as invalid archives and need separate inspection. These errors are not evidence that the ROM APKs themselves are corrupt.
- The currently matched `com.mediatek.ims` donor is version 36 (SDK 36), while target is version 33 (SDK 33), with permission deltas. Do not replace the camellia IMS package: beryl's IMS is coupled to its different modem/RIL/framework and carrier configuration. Preserve the pinned camellia IMS plus India stock vendor/modem dependencies; Jio VoLTE remains untested.
- The inventory classifier currently counts overlay APKs as ordinary APKs because extension matching precedes overlay-path matching; the overlay category is therefore zero and must be corrected before overlay analysis.
- Preliminary decision: do not transplant any donor boot/kernel/vendor/odm/firmware/modem/HAL, framework JAR, telephony or IMS stack. Prioritize non-executable visual assets; app/overlay candidates require complete metadata, signatures, dependency closure, policy and runtime validation.
- Follow-up engineering: fix overlay classification; run Android 16-capable aapt2 or an independent APK manifest parser; preserve partial metadata; inspect donor mi_ext APK entries; then create a dependency-closed candidate shortlist.
- No Android source build, ROM modification, flash or device test has occurred.

## 2026-12-11 — Run 24 findings translated into parser and inventory fixes
- Added `RUN24_FIRST_INVENTORY_FINDINGS.md` with exact counts, limitations and conservative porting decisions. Report commit: `9fe6eaf1effbb3745b72d5ac8e8d3491a204fb3f`.
- The APK parser now retains package identity, SDK and permission lines when `aapt` returns a non-zero exit after emitting partial output. It records per-command exit codes and marks records as partial rather than silently treating them as complete. APKs with no recoverable package identity remain hard errors. This avoids discarding useful metadata from aapt's resource-table/manifest errors.
- Added a unit test for partial badging/permission output. Comparator now reports partial metadata counts as well as hard parse errors.
- Corrected inventory category precedence so overlay APKs are identified as overlays rather than being swallowed by the generic APK extension test. APK parsing still scans all `.apk` files independently.
- Workflow now triggers when audit tools change, not only when the workflow YAML changes.
- Code commits: parser `982108b4ab3a5f9596c6f873256519b0066bdb4d`; test `273dc6b374819fc3372381b0658cdf53858d10e7`; comparator `446d1d8bc723e3129db37774ef691327aa668750`; workflow/classifier `c32ad38b6671660fa1b92ed35717d4246b2911a3`.
- Run 25 was triggered from the workflow update: https://github.com/Rvkss/PayloadActions/actions/runs/48773579071. At this log update it is in progress, downloading the target Android 16 package. Its later stages will validate the parser changes and corrected overlay counts.
- The current workflow still uses Ubuntu's `aapt`; partial-output preservation is an improvement, not a replacement for a current Android 16-capable `aapt2` scan. Add a current aapt2/independent manifest parser after the Run 25 result is reviewed.


## 2026-12-11 — Run 25 completed and reviewed
- Run 25 completed successfully: https://github.com/Rvkss/PayloadActions/actions/runs/48773579071. Artifact ID `16518590345`, SHA-256 `2e59178fb151f3ecf3b58c14d4ee871b2456a7a728a933def6d806fa3c38dedc`.
- Verified target LineageOS 23.2 ZIP SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af` and beryl OS3.0.303.0.WOQINXM fastboot archive MD5 `d01576a00fce56df137f5bb6e24a164f`.
- Inventory counts (target/donor): APK 112/209; framework JAR 45/75; overlay APK 47/88; permission XML 115/71; native libraries 2,347/956; init/config 165/58. Donor-only overlay paths now correctly classified: 77. Counts are static inventory only, not port approvals.
- APK metadata report contains 159 target and 253 donor records. Target has 103 partial records; donor has 39 partial records and 62 hard parse errors. Both scans are incomplete. Only 16 package matches were reported. Signatures, shared UID, complete framework/API references, privileged allowlists, native linker closure, SELinux and runtime are not proven.
- Donor `com.mediatek.ims` is version 36 / SDK 36 versus target version 33 / SDK 33, with permission deltas. Preserve the pinned camellia IMS and India-stock modem/vendor stack; beryl IMS is not a safe replacement.
- Detailed report committed on workbench branch as `hyperos3-camellia/RUN25_INVENTORY_REVIEW.md` (commit `5506374dced0a6da813c756fe680eb54f779746f`).

## 2026-12-12 — Run 89 started for expanded static audits and resource-only review
- Triggered workflow commit `733c195ddf9f05aadbb599b01b966f40b2245548`; run 89: https://github.com/Rvkss/PayloadActions/actions/runs/48917497607.
- This run includes APK signer certificate comparison, APK permission/privileged policy audit, DEX Xiaomi/MIUI API type-reference audit, ELF DT_NEEDED dependency inventory, and a bounded resource-only review ZIP for wallpapers/fonts/sounds/theme assets. The resource pack explicitly excludes APKs, JARs, native libraries and firmware; it is not a flashable package.
- At the first status check, the runner was installing archive tools; ROM downloads, extraction and audits were still pending. Do not claim any of these expanded audits passed until the artifact and job logs are reviewed.
- No Android source build, ROM modification, flashable ZIP, device flash or M2103K19I/Jio validation has occurred.

## 2026-12-12 — Run 89 completed and static audit reviewed
- Run 89 completed successfully: https://github.com/Rvkss/PayloadActions/actions/runs/48917497607. Artifact ID `16591334583`, SHA-256 `f24b0b2273a50a035f25fe39e11671357518ae61d9d22aa533b51f9a60403631`.
- Detailed review committed as `hyperos3-camellia/RUN89_STATIC_AUDIT_REVIEW.md`, commit `bc58c6a92ef0ffdb02057ff9f1176e16b629e53d`.
- Inventory: target 9,082 files, donor 6,518, 6,335 donor-only review items. Path inventory reports APK 112/209, framework JAR 45/75, overlay 47/88, permission XML 115/71, native libraries 2,347/956 and init/config 165/58 (target/donor).
- APK metadata comparison is complete for its scan scope (159 target, 287 donor; no parse errors), but signer audit covers 159 target and 354 donor APKs. All were cryptographically verified; among 43 matched package variants, zero certificate digests match. No donor APK is approved for direct replacement.
- DEX audit found 133 donor APKs with Xiaomi/MIUI vendor type references and substantial missing donor framework class providers in the target framework. Framework JARs and MIUI service stack are not drop-in.
- ELF audit inventoried 2,368 target and 2,800 donor shared objects; flags 900 donor libraries with missing target dependencies, 114 machine/ABI mismatches and 853 device-critical named libraries. No donor native library copying approved.
- Permission audit processed 8,306 permission requests; 5,782 permission names are not defined in the target permission XML inventory. Two donor removable-APK XML files failed parsing due to multiple document roots. This is static policy triage, not runtime enforcement proof.
- Resource-only pack contains 739 resources / 234,188,788 uncompressed bytes and excludes APK, JAR, native libraries and firmware. It is not flashable and proves no compatibility.
- Policy release gate remains automatic merge=false and flashable ZIP=false. No build, flash, boot, camera, modem/IMS, Jio VoLTE, fingerprint, Wi-Fi/BT or stability test has been performed.
- Next: investigate scan-scope/count differences and zero-byte APK stubs; review the five first-wave APK candidates one by one; map overlay/resource dependencies; keep telephony, IMS, security, SystemUI, Settings, launcher, camera, native and hardware-facing components blocked until device-specific evidence exists.


## 2026-12-12 — First-wave APKs individually reviewed against DEX dependency evidence
- Added `RUN89_FIRST_WAVE_APK_REVIEW.md`, commit `cc2d873ce2ecebc1885f025f351cfa9ddb9f209a`.
- The five policy-ranked first-wave APKs (Sound Recorder, Theme Manager, File Explorer, Gallery and HyperOS Wallpaper) all have donor Xiaomi/MIUI vendor type references absent from the target framework inventory: 9, 23, 20, 37 and 19 missing type references respectively.
- DEX vendor-reference counts are 8,462 (Recorder), 5,771 (Theme Manager), 2,618 (File Explorer), 16,269 (Gallery) and 1,602 (Wallpaper). Examples include MiuiAudioPlaybackRecorder, ThemeResources/ThemeNativeUtils, Xiaomi mirror services, MiShare binder interfaces and Mimotion services.
- These apps also request privileged or broad system capabilities. Wallpaper APK is not equivalent to standalone wallpaper images; it depends on MIUI theme and Mimotion service APIs.
- Decision: none of the five are approved for install/copy. Prioritize independent non-executable assets and target-native reimplementation of visual features. Continue to block privileged framework-bound packages.


## 2026-12-12 — APK inventory scope discrepancy isolated
- Added `RUN89_INVENTORY_SCOPE_RECONCILIATION.md`, commit `98f0e101f4544b86e84e2ad4599dcecd29bbe3b1`.
- Artifact contains 58 zero-byte target entries and 46 zero-byte donor entries. Four donor APK paths are zero-byte placeholders (Calendar, messaging, Contacts, MtkCalendar); they are not usable APKs and must not be interpreted as corrupted installable packages.
- Distinct counts remain: path inventory APK 112/209; metadata comparison 159/287; signer audit 159/354 (target/donor where applicable). Target metadata/signer counts align; donor scopes do not. Current artifact lacks canonical per-stage path manifests to fully reconcile these counts.
- Tooling follow-up: create a canonical APK path manifest with partition, size, hash, package identity and parse/verification status; report empty placeholders separately; reconcile valid non-empty APK path sets across metadata, signer, DEX and inventory audits. No integration or release-gate change.


## 2026-12-12 — Run 89 overlay and resource taxonomy completed
- Added `RUN89_OVERLAY_RESOURCE_TRIAGE.md`, commit `6d1a15c520e5e7562fcc2cf73d211ff551cc421b`.
- Overlay comparison: target 47, donor 88, donor-only 77, common relative paths 11; all 11 common-path pairs have different SHA-256 hashes. No donor overlay is an exact binary match.
- Donor-only overlay paths include 35 MIUI/beryl/telephony/security/theme-oriented items, 38 AOSP/GMS/device-config items, 3 carrier/region overlays and 1 SettingsProvider customization. All remain blocked/hold until aapt2 manifests, target package/resource IDs, overlayable policies, signatures, partition and device config are validated.
- Target already has camellia-specific CarrierConfig, Telephony, Wi-Fi, SystemUI, Settings and Frameworks overlays; preserve them.
- Resource pack taxonomy: 58 font files (~87 MB), 264 audio files (~33.3 MB), 222 MIUI icon/theme assets (~6.3 MB), 87 wallpaper-related files (~84.8 MB), 65 precust theme preview assets (~13.6 MB). Categories overlap and are not additive. Everything remains review-only pending licensing, metadata, format and integration checks.
- Lowest technical-risk route is to evaluate standalone wallpaper/preview images first; fonts, audio, MIUI icon assets and preview-theme assets have additional configuration/resource dependencies. No assets copied into target.


## 2026-12-12 — Run 90 launched with real overlay APK manifest bundle
- Added `tools/overlay_static_audit.py` (commit `53f894fdd0cc43828c04d5fc0c2d21a749c89305`) and unit test `tools/tests/test_overlay_static_audit.py` (commit `db03c3929e12c3a4c6951ec77918cce9bf199962`). Local unit test passed.
- Workflow updated to include both paths, run the overlay audit, package non-empty target/donor overlay APKs into a separate read-only ZIP, and capture `aapt dump badging` plus `aapt dump xmltree` manifest output. Zero-byte placeholders are explicitly skipped. No APK is installed or copied into a ROM image.
- Workflow update commit: `a4da7b5c4f6d386c4a9e3e958a55282e3bf07fdf`.
- Run 90 triggered: https://github.com/Rvkss/PayloadActions/actions/runs/48920001752. Initial poll: job started; tool checkout passed; dependency installation was in progress; no artifact yet. Wait for actual completion and inspect both overlay bundle and JSON before drawing manifest-level conclusions.


## 2026-12-12 — Overlay manifest command hardening and follow-up runs
- During review of the new overlay tool, corrected the `aapt dump xmltree` invocation to explicitly request `AndroidManifest.xml`; the initial implementation omitted this required argument. Fix commit: `1acb3add843f070b497fb5044424d950b0f00664`.
- Added a unit test asserting the XML tree command targets `AndroidManifest.xml`; test commit: `a80271333a34980a3e7d901b0d6fa8fbea4df81d`. Both overlay-tool unit tests passed locally after the fix.
- Workflow run 90 (older tool revision): https://github.com/Rvkss/PayloadActions/actions/runs/48920001752 — in progress at last poll; it may produce incomplete manifest XML-tree output because it checked out before the fix.
- Workflow run 91 (fixed tool): https://github.com/Rvkss/PayloadActions/actions/runs/48920073829 — in progress at last poll.
- Workflow run 92 (fixed tool plus explicit test): https://github.com/Rvkss/PayloadActions/actions/runs/48920096605 — in progress at last poll.
- Run 91 and 92 are duplicate extraction jobs triggered by sequential fixes; prefer Run 92 as the final authoritative artifact if it completes successfully. Inspect run 90 only for baseline comparison. No device image modifications, flashable package or phone-side tests are involved.


## 2026-12-12 — Parallel engineering batch organized
- Added `PARALLEL_ENGINEERING_WORKPLAN.md` (commit `ff56f850d529e434c6764c031d794604152c9be2`) to run extraction, overlay review, APK/framework dependency mapping, native/ABI preservation, source pinning, feature selection and release engineering as independent workstreams where possible.
- Added `M2103K19I_JIO_VALIDATION_CHECKLIST.md` (commit `245fc9a6cb5ebc18ec3e922390147289a0c25357`) so exact India SKU and Jio tests are recorded as NOT TESTED until run on the physical handset.
- Re-polled extraction/overlay workflows: Run 90 (48920001752), Run 91 (48920073829) and Run 92 (48920096605) remain in progress. All three have completed ROM downloads; Run 90 and Run 92 completed outer archive extraction, and are processing logical partition/filesystem extraction. Run 91 is still finishing outer archive extraction. No new artifacts are available yet.
- Prefer Run 92 as the authoritative run because it includes the corrected `aapt dump xmltree APK AndroidManifest.xml` command and explicit unit test. Runs 90/91 are duplicate extraction jobs from earlier commits; compare only if needed.
- This batch adds planning and validation artifacts only. No donor binaries were copied, no ROM image was modified, and no build/flash/device test was performed. Automatic merge and flashable ZIP gates remain closed.


## 2026-12-12 — Acceleration pass: workflow fix and feature triage
- Run 90 failed at the overlay step because the workflow passed four literal backslashes after the Python command; the shell treated the following options as separate commands. ROM downloads, outer extraction, logical partition extraction, inventories, source archive inventory and resource-pack generation had completed successfully before that failure.
- Corrected the workflow to invoke `overlay_static_audit.py` on one command line; fix commit `d7f2ef3f10f9b138265592f0542a8e2121f2f8b4`.
- New Run 93 started from the corrected workflow: https://github.com/Rvkss/PayloadActions/actions/runs/48920964488. At last poll it was downloading the target Android 16 ROM; no completion/artifact claimed yet.
- Run 92 reached the overlay step but failed with the same pre-fix command quoting; it is not authoritative for overlay results. Run 91 was still creating component inventory at last poll. These older runs cannot be retroactively fixed; Run 93 carries the correction.
- Added `FEATURE_INTEGRATION_TRIAGE.md`, commit `9147724a3cfbc43acd142b65e43262a838e16330`. It prioritizes image-only wallpaper/preview review first, holds fonts/audio/icons for licensing/configuration review, blocks all five first-wave donor APKs, holds donor overlays for manifest/resource policy checks, and prohibits cross-device native/hardware binary transplant.
- Run 89 evidence reviewed directly from its extracted JSON: 739 resource-only files / 234,188,788 bytes; APK ranking tiers 5 first-wave static-review, 62 blocked, 180 later-review and 64 optional-GApps variants. The five first-wave APKs have 53–85 requested permissions each and remain blocked; static permission counts are not runtime grants.
- No donor executable or hardware binary was copied. No ROM build, flash or device test was performed. Release gates remain closed.


### 2026-12-12 — India SKU kernel defconfig comparison
- Compared pinned camellian GL, IN_EEA, ID and generic kernel defconfigs.
- Found no explicit India-only `camellian_in_defconfig` in the enumerated set. GL vs IN_EEA differs in 16 entries, including ZRAM writeback, log buffer, VOW dual-mic, USB NCM and EROFS/appended-DTB settings.
- Kept upstream GL config unchanged pending exact stock India config evidence. See `INDIA_SKU_KERNEL_DEFCONFIG_COMPARISON_2026-12-12.md`.
- No kernel build or flash performed.


### 2026-12-12 — Reproducible kernel defconfig tooling
- Added `tools/kernel_defconfig_compare.py` plus unit tests for parsing Kconfig enabled/disabled symbols and reporting static diffs.
- GitHub Actions tooling checks passed (runs 48921611306, 48921614911 and 48921661005).
- The tool deliberately does not resolve Kconfig defaults/dependencies or select/approve a kernel config.
- Corrected extraction run 93 remains in progress at component inventory/comparison; no overlay artifact is available yet.
