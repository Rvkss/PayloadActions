# HyperOS 3 camellia continuation checkpoint — 2026-12-12 (carry-forward)

## Baseline and branch safety
- Target remains Redmi Note 10T 5G India M2103K19I / camellia / MT6833 / 4GB.
- Android 16 target base: LineageOS 23.2. HyperOS 3 donor: Redmi Note 14 5G India beryl OS3.0.303.0.WOQINXM; donor user-space/resource reference only.
- No flash to the daily handset. No ROM build or flashable ZIP exists yet.
- New isolated branch: `hyperos3-camellia-integration-carryforward`, created from port checkpoint commit `8b73b5f855e6d0b7280cc29d13ad3ae4540099db`.
- Integration workbench compared against port: diverged; workbench is 77 commits ahead and 121 behind at comparison time. Do not merge wholesale.

## Newly completed verification
1. Previously pending SystemUI/Settings source review run `48936973895` completed SUCCESS. Job `150512535446`; all seven substantive steps completed. Artifact `16601172836`, name `camellia-hos3-systemui-settings-review`, SHA-256 `37d04acc08305ee288e3941edbe9c7c538cf9d05c0f2c34d4fcfff5561261d9b`.
2. Review report `SYSTEMUI_SETTINGS_RRO_SOURCE_REVIEW_2026-12-12.md` inspected. Existing camellia static vendor RROs already target SystemUI and Settings. Eight existing resource names/types match the pinned Android 16 source. This is source-level verification only: overlay compilation, idmap2, enablement and runtime visuals remain untested. Keep fingerprint side-sensor coordinates unchanged pending geometry test; no donor APK replacement.
3. Port/workbench comparison re-run from port head `8b73b5f855e6d0b7280cc29d13ad3ae4540099db` to workbench head `95ac3d190f77616c34684b199846da058ba63083`: 77 workbench-only / 121 port-only commits, diverged.
4. Created isolated carry-forward branch from port head. Selectively added:
   - `tools/camellia-integration.sh` — guarded preflight/sync/integrate/build entry points; requires x86_64 Linux, 64 GiB RAM and 400 GiB free disk; integrates 4GB profile and six reviewed shared patches; refuses build without vendor blobs.
   - `.github/workflows/camellia-partial-source-sync.yml` — reproducible partial source sync and six-patch apply-check workflow, pinned to device-tree revision `b66891910372565684035903164a1aadb916cd69`.
   - Existing 4GB patch and local manifest were already present on the port base and remain unchanged.
5. New commits:
   - Script: `6c5b113d8da681873797121422fc259e2e1b7ab8`
   - Workflow: `cd36b78d9d3f59ab73c76cf10c6435e73d5607df`
   Both files were re-fetched from the new branch and verified present.
6. No new workflow run was found for the new workflow commit at checkpoint time. Do not claim the new workflow passed. The prior disposable partial-source sync remains run `48936891572`, artifact `16600457231`; do not repeat without changed inputs.

## Existing integration decisions retained
- 4GB heap profile is `phone-xhdpi-4096-dalvik-heap.mk`, not 6144.
- Six reviewed patches: Bluetooth A2DP reconnect; Wi-Fi country-code fallback; Wi-Fi SoftAP channel sharing; MTK Codec2 dequeue-fence; FMRadio RDS LP64; sensors multihal vendor-type conversion.
- Four deferred patches remain deferred: Bluetooth sniff-subrating; Bluetooth stray-command response; Wi-Fi configure-chip quirk; LiveDisplay sysfs parameterization.
- Exact India V14.0.6.0.TKSINXM vendor/modem/firmware and India connectivity firmware differences must be preserved.
- India M2103K19I SKU mapping, product/vendor fingerprint split, Jio IMS/VoLTE/5G, IPsec/linker/SELinux closure remain release gates.
- Beryl hardware partitions, boot/vendor/odm/modem/firmware/dtbo/vbmeta/kernel and hardware HAL binaries must not be transplanted.

## Current truth / blockers
- SystemUI/Settings source review: PASS.
- Existing RRO compile/idmap/runtime: NOT DONE.
- Branch selective carry-forward: files added and re-fetched; CI on new branch NOT YET VERIFIED.
- Full Android source sync: NOT COMPLETE.
- Canonical full source patch integration: NOT COMPLETE; prior six patches applied only in disposable CI workspace.
- Exact M2103K19I India proprietary blob extraction: NOT COMPLETE.
- Full ROM build/ZIP: NOT STARTED.
- Exact handset boot, camera, audio, Wi-Fi, Bluetooth, sensors, Jio VoLTE/5G: NOT TESTED.
- Release/flash: BLOCKED.

## Next exact steps
1. Trigger/verify the new branch partial-source workflow; inspect job logs and artifact, fix workflow trigger if needed.
2. Add a dedicated validation workflow for the carry-forward script (shell syntax, YAML parse, patch/manifest presence and six upstream patch URLs) without pretending this is a ROM build.
3. Complete India product identity, VINTF/HAL, partition/boot/DTB/recovery and IPsec/SELinux dependency closures.
4. Obtain a qualified Linux build host; only then full sync, exact India blob extraction, integrate, compile overlays/idmap, run build and release gates.


## Continuation update — 2026-12-12 (subsequent turn)
7. Re-inspected all ROM-related branches. Found an additional `hyperos3-camellia-build-integration` branch that was not in the prior checkpoint. Compared it against port: diverged, 15 commits ahead / 5 behind, with 10 changed paths. No wholesale merge.
8. Selectively reviewed the additional branch:
   - Its local manifest pins six shared Android projects to the exact revisions used by the six reviewed patches. Copied this manifest into carry-forward; this closes a reproducibility gap in the first carry-forward manifest.
   - Its `tools/camellia-integration.sh` adds exact shared-project revision assertions and verifies all six patches are applied before `mka bacon`. Adopted this hardened script.
   - Copied three read-only device-capture helpers: `tools/capture-camellia-india-identity-termux.sh`, `tools/capture-camellia-india-identity.sh`, and `tools/capture-camellia-india-radio-state.sh`. They collect an explicit property allowlist and avoid serial/IMEI/user files. They have not been run on the user's handset.
   - Reviewed `0002-camellia-india-product-identity.patch` but deliberately did NOT adopt/apply it: generated Android 16 partition build.prop and the exact India M2103K19I runtime identity must be verified before changing product identity. Treat it as a candidate only.
9. Current carry-forward commits added since prior checkpoint:
   - Hardened script: `de8f48bf7cc24f692a93b2f610d69254fc6e2dd8`
   - India-pinned local manifest: `d550ee662e302730e5db6ce2190023b714192ec7`
   - Termux identity helper: `0872f23a55d78f71971c326812431f58ff2a7cda`
   - ADB identity helper: `4cc78e54cbf51c7c3af2ffbce305b05a7700cfb4`
   - ADB radio/RSC helper: `58722f2bbda27c057e6f8897c28f50daafd8a7e3`
   - Static workflow first version: `934a7e79ade8353957ab6285923259dc727e3438`; it had an indentation defect and its run failed without creating a job. Rewritten to a simpler static validation workflow.
   - Static workflow correction: `d36ca0861ea11991b95d01e00c8786256c95234b`; run `48938467093` failed with no jobs (no actionable job log exposed).
   - Simplified static workflow: `133e993499b68426ed8e9c61ad81b27bd2ab1bc2`; its validation run `48938511175` is currently IN_PROGRESS at checkpoint time. Do not call it passed until completed.
10. Partial source integration CI:
   - Run `48938146442` completed SUCCESS. All steps passed: checkout, repo install, source initialization, selected project sync, 4GB profile apply/check, six shared patch apply/check, artifact upload. Artifact `16601690485`, name `camellia-partial-source-integration-review`, SHA-256 `01bca405d18b17b4dbd7887fb39e360a9f7e719de2092eefcddbab0676b56704`.
   - Downloaded and inspected artifact. It contains the six explicit APPLIED records: Bluetooth A2DP reconnect; Wi-Fi country-code fallback; Wi-Fi SoftAP channel sharing; MTK Codec2 dequeue-fence; FMRadio RDS LP64; sensors multihal vendor type.
   - Important: this is a fresh disposable CI workspace. It proves source sync and patch application against the then-current default revisions, not a committed persistent full Android source tree or ROM build.
   - After adding six `extend-project` pins to the manifest, a second run `48938402910` started. It has initialized successfully and is still syncing selected projects at checkpoint time. It is the run that must prove the newly pinned revisions and patches together; no artifact yet.
11. Carry-forward branch now compares to port as diverged, 12 commits ahead / 2 behind, with 8 changed paths. The two behind commits are retained on the source branch; do not merge or force-update either branch.
12. No build host was provisioned; no full source sync, exact India blob extraction, product identity patch application, ROM build, flashable ZIP, or handset flash has occurred.

## Current next actions
1. Poll run `48938402910` and static validation run `48938511175`; inspect job steps/artifacts. Fix any pin/apply or static validation failures.
2. If the pinned sync run passes, retain its artifact and update this checkpoint with exact SHA/digest. Do not rerun unless inputs change.
3. Review exact India product identity patch against pinned device tree and stock build.prop; keep un-applied until build-generated partition identity is verified.
4. Continue boot/recovery/partition geometry and VINTF/HAL/SELinux/IPsec closure. Maintain the no-flash gate.


## Latest CI update — 2026-12-12
13. Static validation workflow was simplified after its first version failed due malformed heredoc indentation. The corrected workflow run `48938511175` completed **SUCCESS** (job `150517546095`). Passed:
   - `bash -n tools/camellia-integration.sh`
   - `git apply --stat` on the 4GB patch
   - XML parsing and validation of 8 manifest projects + 6 pinned `extend-project` revisions
   - checks that all six patch names and 4GB profile/host resource gates are wired into the script
   - HTTP fetch checks for all six pinned upstream patch files
   No ROM build was performed by this static workflow.
14. Partial source sync run `48938146442` is confirmed fully SUCCESS, including artifact upload. Artifact `16601690485` was downloaded and inspected; its `applied-patches.txt` contains all six APPLIED entries. This run used the pre-extend-project manifest and is not the final pinned-revision proof.
15. Pinned-manifest partial source sync run `48938402910` remains IN_PROGRESS. Checkout, repo install, and source initialization passed; selected source project sync is still running. Patch-application step has not started; no artifact yet. Do not duplicate it while active.
16. The initial static workflow attempts `48938355109` and `48938401884` failed before creating a job due the first malformed workflow version. The corrected workflow run `48938511175` is the authoritative static-validation result and passed.

## Current exact state
- Carry-forward branch head after checkpoint: see GitHub branch history; branch comparison to port is diverged, 12 ahead / 2 behind, 8 changed paths.
- Static integration-bundle validation: PASS (run `48938511175`).
- Disposable partial source sync and six patch application: PASS (run `48938146442`, artifact `16601690485`).
- Six shared projects are now explicitly pinned in local manifest; second sync run `48938402910` is the pending proof for the pinned revision set.
- Exact India identity capture scripts are committed but not run on the phone.
- Product identity patch `0002-camellia-india-product-identity.patch` remains reviewed-only and not carried into the integration branch.
- No full source tree, exact India blob extraction, real build, ZIP, or handset test exists. No flashing authorized.


## Continuation update — pinned sync completed and helper review (2026-12-12)
17. Pinned-manifest source sync run 48938402910 has now completed SUCCESS. Job 150517198952; all steps passed: checkout, repo installation, source initialization, selected-project sync, 4GB profile application, six shared-patch application, artifact upload. The log explicitly shows repo sync has finished successfully and six APPLIED records. This is a disposable partial source workspace, not the full Android 16 tree and not a ROM build.
18. Downloaded and inspected artifact 16601239316, camellia-partial-source-integration-review. Its applied-patches.txt records:
   - Bluetooth A2DP reconnect after profile drop
   - Wi-Fi country-code chip fallback
   - Wi-Fi SoftAP STA-channel sharing
   - MTK Codec2 dequeue-fence leak
   - FMRadio RDS LP64 structure
   - Sensors multihal vendor type
   Artifact SHA-256: 9e5d2f3bedc44463ea4f1a05e5b0c0d6b827417669cca672e32752670df795d4.
19. SystemUI/Settings review run 48936973895 was independently rechecked as SUCCESS (job 150512535446). Downloaded and inspected artifact 16601172836 (camellia-hos3-systemui-settings-review, SHA-256 37d04acc08305ee288e3941edbe9c7c538cf9d05c0f2c34d4fcfff5561261d9b). It confirms the Android 16 source paths/revisions and existing camellia SystemUI/Settings RRO module contracts. The report's explicit overlayable-block section is empty; resource-name existence and old RRO module definitions alone do not prove new overlay legality. Build-time AAPT2/idmap2, overlayable policy, product partition, priority and runtime enablement remain unverified. Keep donor RRO/APK transplant blocked; preserve fingerprint sensor geometry pending exact handset test.
20. New code review found a real capture-helper defect: Termux helper's /proc/cmdline regex matched only bare androidboot.hwc/sku keys, not key-value tokens. Fixed it to capture values using (hwc|rsc|product.hardware.sku|sku)=. Commit 90c9480d55600c366df78fea88a08bc2fea03248.
21. Extended static validation workflow to syntax-check all three read-only India identity/radio capture helpers and check that serial/IMEI/IMSI/ICCID properties are not requested; added a bootconfig-value assertion. Commits:
   - b970dca7b720bdc38df28ebc3e2390b9b33d0716 initial extension
   - 753473be56236388e8d1839c0525b9fd7d4fba90 tightened checks
   - 40f7e702fd76606c0e584ec7e0401275dba59bd7 corrected regex escaping
   No workflow run is visible yet for these latest workflow/helper commits; do not claim their new checks passed. Previous static validation run 48938511175 remains PASS for the earlier version of the workflow.
22. Rechecked main-branch supplemental workflows:
   - .github/workflows/inspect-hyperos3-beryl-donor.yml exists but no run is associated with the inspected commit. It points to the same pinned OS3.0.303.0.WOQINXM beryl Android 16 OTA. It is a future read-only extraction workflow, not proof of a new donor extraction. Do not repeat the already completed base/donor inventory and APK/framework comparison (workbench audit previously recorded 9,082 base files and 6,518 donor files plus 26 audit checks).
   - .github/workflows/camellia-ipsec-stock-review.yml exists on main; no run is associated with its inspected commits. Do not claim the missing focused stock ELF/init artifact was generated. ipsec_mon/rc remain excluded pending verified dependency and policy closure.
   - .github/workflows/camellia-unattended-health-check.yml is a scheduled static/unit-test health check on the port branch; it is not a full source build or unattended ROM integration.
23. Branch comparison now reports carry-forward as diverged from port, 18 commits ahead / 2 behind, 8 changed paths. No branch was merged or force-updated.

## Updated exact state
- Pinned partial source sync + 4GB patch + six selected shared patches: PASS, run 48938402910, artifact 16601239316, digest above.
- Earlier partial sync on unpinned manifest: superseded for pin verification; retain its artifact only as historical evidence.
- SystemUI/Settings source review: PASS, run 48936973895, artifact 16601172836. Overlay compilation/idmap/runtime: NOT DONE.
- Static validation of earlier integration bundle: PASS, run 48938511175. Latest added helper checks: COMMITTED, NOT YET RUN/VERIFIED.
- Full Android source sync, India proprietary blob extraction, complete VINTF/SELinux/IPsec closure, full ROM build, ZIP and handset tests: NOT COMPLETE.
- No flashing performed; release remains BLOCKED.

## Next exact actions
1. Obtain a fresh static workflow run for the latest carry-forward head and confirm helper shell syntax/privacy assertions; if no run appears, investigate branch Actions trigger/settings before editing again.
2. Finish boot/recovery/partition/DTB geometry from exact camellia device tree and India stock firmware; preserve the no-dedicated-recovery-in-boot-image constraint and verify boot/vendor_boot partition map before release packaging.
3. Continue India SKU identity and IMS/IPsec dependency closure; run the focused stock ipsec workflow only if its missing evidence is still not present in previous artifacts.
4. Keep donor extraction/inventory completed work as source of truth. Start actual donor component compatibility classification from existing inventory reports; do not rerun bulk extraction.
5. Provision a qualified x86_64 Linux build host (>=64 GiB RAM, >=400 GiB fast free disk); then full sync, exact India blobs, compile overlays/idmap, run VINTF/SELinux/ELF/package/partition/AVB gates, build and test on spare M2103K19I.


## New boot / partition / VINTF source audit — 2026-12-12
24. Inspected exact pinned camellia device-tree files at revision b66891910372565684035903164a1aadb916cd69: BoardConfig.mk, rootdir/etc/fstab.mt6833, manifest.xml, compatibility_matrix.xml, lineage_camellia.mk and libinit/init_xiaomi_camellia.cpp.
25. Added report hyperos3-camellia/INDIA_BOOT_PARTITION_VINTF_AUDIT_2026-12-12.md (commit 950bde3ab66a4c5ca95c4f221b34b0a126574063). It records exact blob SHAs, partition declarations, boot/recovery layout, India SKU source mapping, product identity mismatch and VINTF/kernel risk.
26. A scripted assertion against the exact source files checked 14 facts and all passed:
   - boot 67,108,864 bytes; DTBO 8,388,608 bytes;
   - super 9,126,805,504 bytes; dynamic group 9,122,611,200 bytes;
   - A/B slot-selected boot and dynamic system/system_ext/vendor/product;
   - recovery-as-boot and no separate recovery entry in the fstab;
   - device VINTF target-level 6 and IMS radio instances;
   - India M2103K19I mapping exists for HWC=India + SKU=camellia;
   - product makefile still defaults to M2103K19C / Global TKSMIXM;
   - OTA kernel requirement enforcement is disabled with the 4.14.357 kernel.
   These are source assertions, not a live partition dump, check_vintf pass, build or runtime test.
27. Important exact India mapping detail: the device-tree libinit source explicitly maps HWC=India + SKU=camellia to M2103K19I, while HWC=CN + SKU=camellia maps to M2103K19C. If HWC is missing, the catch-all can resolve as M2103K19C. The user's previously recorded properties did not prove ro.boot.hwc=India. Run the read-only identity capture before product identity changes; do not assume India SKU mapping is active at runtime.
28. Recovery/boot safety: BoardConfig says BOARD_USES_RECOVERY_AS_BOOT=true, boot partition 64 MiB, DTBO 8 MiB, boot header v2 with DTB included, device-specific prebuilt DTBO. The fstab has A/B slot-selected boot and dtbo/odmdtbo, no separate recovery partition entry. Preserve the exact camellia stock DTBO (tree comment MD5 69f38af3796c4b8512eef0aa8910eaeb); never substitute Beryl DTBO or boot/recovery.
29. VINTF/kernel risk remains explicit: device manifest target-level 6; Linux 4.14.357-openela; product disables OTA kernel requirement enforcement because Android 16 FCM 6 config expectations exceed the 4.14 config surface. This is not a clean VINTF pass. Run check_vintf against generated target images and exact stock India vendor before any release.
30. Product identity remains open: lineage_camellia.mk still defaults PRODUCT_MODEL=M2103K19C and Global TKSMIXM build fingerprint, despite libinit's India model override. Keep candidate India identity patch un-applied until actual M2103K19I HWC/SKU and generated Android 16 build.prop sources are confirmed.
31. BoardConfig uses test AVB keys and a hashtree-disabled flag for custom builds. Bootloader must remain unlocked; never relock with test-key images.

## Updated next steps
1. Capture actual target handset ro.boot.hwc and ro.boot.product.hardware.sku; verify HWC=India and SKU=camellia.
2. Capture actual GPT/by-name partition sizes and slot map from M2103K19I; compare with BoardConfig values above.
3. Complete check_vintf, manifest/service registration, kernel/vendor VNDK and AVB validation against generated images.
4. Continue exact India IMS/IPsec linker + SELinux + init dependency closure.
5. Static workflow latest helper-check changes remain committed but no new run is visible yet; trigger/verify them before claiming validation.
6. Keep no-flash release gate. Full source build and exact handset testing remain blocked on qualified build host and spare M2103K19I test device.


## Latest CI verification — 2026-12-12
32. The extended static workflow for the corrected Termux/ADB capture helpers completed SUCCESS: run 48938736052, job 150518285348. All steps passed:
   - shell syntax for integration script and all three read-only capture helpers;
   - pinned manifest and integration contract checks;
   - capture helper privacy/identifier-minimal assertions;
   - bootconfig SKU token value-capture assertion;
   - six pinned upstream patch source URL checks.
   No artifact was expected or produced. This validates script syntax/contracts only; it does not run the helpers on the handset or build the ROM.


# Run 94 — India blob selector and exact product preflight (2026-12-12)

## Scope
This is a source/metadata integration checkpoint only. It does not extract proprietary binaries, compile Android, create a ROM ZIP, or flash a handset.

## Verified inputs
- Camellia device tree: `cristidclxvi/android_device_xiaomi_camellia` revision `b66891910372565684035903164a1aadb916cd69`.
- India stock source: MIUI 14 `V14.0.6.0.TKSINXM`, archive MD5 `940393ef3cb6e722b8953ad14247dc16`.
- Lineage extract-utils: `LineageOS/android_tools_extract-utils` revision `44e3b07397a339c2721c637e40cb73159c78ad46`.
- Target lunch product: `lineage_camellia-bp4a-userdebug`; no India-specific lunch product exists in the pinned upstream AndroidProducts.mk.
- 4GB patch: `0001-camellia-4gb-dalvik-heap.patch`, changes the 6GB heap profile to `phone-xhdpi-4096-dalvik-heap.mk`.

## New India proprietary-list handling
- Carried forward `hyperos3-camellia/proprietary-files-india.txt` (65,267 bytes; 1,280 non-comment entries).
- Added exact transformation validator `tools/validate-camellia-india-proprietary-list.py`. It requires the list to equal the pinned Global list plus exactly eight India connectivity SHA1 overrides and three audio-parameter source/destination remaps.
- Added `tools/verify-camellia-india-connectivity-firmware.py` to verify all eight TKSINXM Bluetooth/Wi-Fi SOC2 firmware hashes under the extraction-utils output root.
- Added `0003-camellia-india-extraction-switch.patch`. It preserves upstream Global extraction as the default and selects the India list only when `CAMELLIA_INDIA_BLOBS=1` is explicitly set. No proprietary binary is included in this repository.
- Pinned extract-utils API in the local manifest because the selector relies on `skip_main_proprietary_file` and `add_proprietary_file`.

## CI evidence
1. Exact product and 4GB preflight: run `48939126500`, job `150519568813` — SUCCESS. It checked the pinned upstream lunch target, applied the 4GB patch in a disposable checkout, and explicitly confirmed the Global product identity remains unresolved. It did not run `lunch` or build Android.
2. India manifest/selector preflight: run `48939450262`, job `150520582043` — SUCCESS. It validated all 1,280 entries against the pinned base, applied the guarded selector patch, Python-compiled the modified extractor and validators, and verified the required APIs at the pinned extract-utils revision.
3. Integration bundle static checks: run `48939600244`, job `150521071587` — SUCCESS. Shell syntax, both patch formats, seven pinned manifest extensions, India blob gates, privacy-minimal capture helpers, and upstream patch URLs passed.
4. Partial Android 16 source sync: run `48939566441` — IN PROGRESS at checkpoint time. It includes the newly pinned `tools/extract-utils` project. Do not start another sync while this run is active; inspect its result/artifact when it completes.

## Important failure corrections retained in history
- Product-preflight run `48939054503` failed due an over-specific grep for a literal trailing slash; `48939084763` then failed because the 4GB patch was applied from the device-tree root with the wrong strip level. The corrected run `48939126500` passed.
- India selector preflight initially exposed malformed hunk line counts/context in the candidate patch. The patch was corrected and the final run `48939450262` passed. Earlier failures are not successful evidence and should not be repeated.

## Integration script hardening
- `tools/camellia-integration.sh` now validates the India proprietary list before applying the selector, pins/asserts extract-utils, requires the exact `vendor/xiaomi/camellia/proprietary` extraction output path, and checks all eight regional connectivity firmware hashes before the build command.
- The previous unsafe permissive check for any generic `vendor/xiaomi` directory was removed.
- These guards passed shell/static CI. They have not yet been exercised against a persistent full Android source tree or real extracted India blobs.

## Current blockers / not done
- No qualified full-build host. The recorded standard Actions runner has about 15 GiB RAM and 86 GiB free disk; project gate remains at least 64 GiB RAM and 400 GiB free disk.
- Full Android 16 source sync and persistent integration are not complete.
- Exact India blob extraction has not been run; all source-list work is metadata only.
- India product model/fingerprint policy remains open: upstream product makefile still defaults to M2103K19C / Global TKSMIXM. Do not spoof or silently override it.
- VINTF/FCM 6 vs Linux 4.14.357 closure, kernel/DTB/recovery/AVB validation, compiled SELinux, ELF/linker, overlay AAPT2/idmap, and complete framework dependency closure remain open.
- No full ROM build, flashable ZIP, spare-device boot test, Jio IMS/VoLTE/5G test, or camera/audio/Wi-Fi/Bluetooth/sensor/thermal/encryption/OTA test has occurred.
- Daily-phone flashing remains prohibited.

## Next exact actions
1. Let run `48939566441` finish; inspect its steps and artifact. It is the only active partial sync for this pinned manifest update.
2. Execute the read-only India identity/radio capture on the actual M2103K19I handset; confirm HWC=India, SKU=camellia, RSC=camelliain, and live slot/partition facts before product identity work.
3. Only after a qualified host and exact source, run India blob extraction with explicit `CAMELLIA_INDIA_BLOBS=1`; verify all eight regional hashes and the full 1,280-entry extraction output.
4. Resolve India product/fingerprint, boot/recovery/DTB/AVB and check_vintf/SELinux/linker/IMS gates before a real build.
5. No flash until a bootable image is built and tested on an expendable exact M2103K19I with a proven recovery/stock-restore path.


## Follow-up verification — AOSP heap source and extraction output path
- Exact product/4GB preflight was extended and passed: run 48939736751, job 150521512076. It confirmed the pinned LineageOS 23.2 branch contains `phone-xhdpi-4096-dalvik-heap.mk` with the 4GB profile values (heap growth limit 192m; heap size 512m).
- Reviewed pinned extract-utils source `44e3b07397a339c2721c637e40cb73159c78ad46`: `ExtractUtilsModule("camellia","xiaomi")` resolves vendor path `vendor/xiaomi/camellia`, and the default proprietary subpath is `proprietary`. This confirms the verifier/build gate root `vendor/xiaomi/camellia/proprietary` matches extract-utils path construction.
- Partial source sync run 48939566441 remains IN_PROGRESS at this update; selected project sync has not completed, so no artifact or six-patch result is yet available.


## Regional firmware cross-consistency CI — 2026-12-12
- India manifest preflight extended with an AST-based cross-check between the eight SHA1 overrides in the proprietary-list validator and the eight expected hashes in the post-extraction firmware verifier.
- Run 48939797783, job 150521710246 — SUCCESS. All 8 path/hash pairs matched exactly; the 1,280-entry derivation, selector patch, pinned extract-utils API and Python compile checks also passed.
- Partial source sync run 48939566441 remains IN_PROGRESS at this checkpoint; source project sync has not yet completed. No new partial-source artifact is available.


## Verified partial Android 16 source sync and carry-forward safety gate — 2026-12-12
- Run 48939566441 completed SUCCESS (job 150520960224). `repo sync` successfully fetched the selected device/kernel/vendor/MTK/IMS/clang/shared framework projects using the then-current local manifest. The disposable CI workspace applied the 4GB Dalvik patch plus six shared Bluetooth/Wi-Fi/Codec2/FMRadio/sensors patches; all patch apply-checks and `git diff --check` passed.
- Artifact 16602276495 (`camellia-partial-source-integration-review`, 369 bytes; SHA256 `9ee1c8b640575d0bd02df9d435847c83496ff3e736549991522d39250e553cec`) was downloaded and inspected. It contains the six APPLIED patch records only, not a ROM or source archive.
- Important run chronology: run 48939566441 used commit `61e7bbf6f0ebea5e7e2ba8a0bf32d26ab3c4b10b`; its sync command did not yet include `tools/extract-utils`. The current manifest pins that project at `44e3b07397a339c2721c637e40cb73159c78ad46`, and the current sync workflow now explicitly syncs and verifies it. A new run is triggered by this workflow update; do not claim extract-utils was included in the older run.
- Current branch head before this update: `5625af935c3b4ccb906538fc6ccade5f860da31f`.
- Build safety tightened: `tools/camellia-integration.sh build` now refuses to use the upstream Global lunch target. It requires an India product makefile, declared `lineage_camellia_in-bp4a-userdebug` lunch target, and explicit M2103K19I / lineage_camellia_in identity before proceeding. Until those gates are satisfied, no build is started.
- Separate integrated-branch workbench run 48939787794 failed only at its candidate India-product assertions (it expected an India lunch target and product file). The pinned upstream tree still has only the Global lunch target; the candidate identity patch is not yet accepted into the carry-forward branch. Keep India fingerprint/product identity unresolved until stock partition properties are independently verified.


# Run 95 — India product identity carry-forward and build safety gate — 2026-12-12

## Work completed
- Carried the India product variant candidate into the active carry-forward branch as `hyperos3-camellia/patches/0002-camellia-india-product-identity.patch`.
- Candidate adds `lineage_camellia_in`, declares `lineage_camellia_in-bp4a-userdebug`, sets `PRODUCT_MODEL := M2103K19I`, preserves `ro.product.mod_device=camellia_in_global`, and strips inherited Global TKSMIXM BuildDesc/Fingerprint overrides.
- Removed the candidate's hardcoded `PRODUCT_VENDOR_PROPERTIES` fingerprint override. Runtime handset capture and extracted stock vendor partition audit disagree on the vendor fingerprint path segment; neither value is now forced into the product makefile.
- `tools/camellia-integration.sh integrate` now applies the India product patch idempotently only after checking the read-only India HWC/SKU and partition fingerprint capture evidence.
- `tools/camellia-integration.sh build` refuses to proceed unless the fingerprint reconciliation file is changed to `STATUS: VERIFIED` and contains one `VERIFIED_VENDOR_FINGERPRINT=` value. After a build it must confirm the generated `vendor/build.prop` matches that exact value.
- Added `INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md` with the conflict and exact resolution procedure. Its current state is BLOCKED.

## Fingerprint discrepancy that must not be guessed
- User handset runtime capture: `ro.vendor.build.fingerprint=Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`.
- Exact stock vendor partition audit: `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`.
- Both share the same Android 12 vendor build ID and SPL, but differ in the product path segment. Resolve by inspecting the exact extracted TKSINXM `vendor/build.prop`, live handset `ro.vendor.build.fingerprint` and `ro.product.vendor.build.fingerprint`, and generated Android 16 vendor build.prop. Do not hardcode either candidate.
- Stock product partition audit separately records `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`; this is not the same property as runtime `ro.build.fingerprint`.

## CI evidence
- Run `48940705421`, job `150524703109` — SUCCESS. Carry-forward integration bundle checks passed shell syntax, patch format, pinned manifest counts/revisions, India product patch identity policy, fingerprint BLOCKED gate, India extraction opt-in and eight-hash checks, read-only capture helper privacy checks, and upstream shared patch source checks.
- Run `48940744506`, job `150524829909` — SUCCESS. The separate integrated branch's disposable device-tree workbench applied the 4GB patch and India product candidate; India lunch target, M2103K19I product model and AOSP 4GB heap profile assertions passed. This is a patch/preflight test, not a full Android source build.
- Run `48939797783`, job `150521710246` — SUCCESS. The India manifest preflight checked the 1,280-entry derivation, guarded selector, pinned extract-utils API and all eight regional firmware hash cross-consistency pairs.
- Run `48939736751`, job `150521512076` — SUCCESS. Exact upstream product/lunch target and 4GB Dalvik heap profile preflight passed; upstream Global identity was explicitly left unchanged.
- Run `48939566441`, job `150520960224` — SUCCESS. Older disposable partial sync applied the 4GB patch and six shared patches. It did not sync `tools/extract-utils` and did not apply the India product variant; artifact 16602276495 was inspected and contains only the six APPLIED patch records.
- Run `48940705447` — IN PROGRESS at report time. It is the first carry-forward partial sync with the pinned `tools/extract-utils` project and India product patch, and will record project revisions plus applied-patch evidence. Its result is not yet claimed.

## Branch reconciliation
Current carry-forward head at the start of this report: `5d9db4206861b90cd8b7d2f5979447460e9bda1d`.
Current compare results versus carry-forward:
- port: diverged, carry-forward ahead 78 / behind 2
- integrated: diverged, ahead 78 / behind 61
- workbench: diverged, ahead 199 / behind 77
- next-stage: diverged, ahead 450 / behind 20
- build-integration: diverged, ahead 81 / behind 21
- main: diverged, ahead 450 / behind 19
No wholesale merge, rebase, force-update or branch deletion was performed.

## Not completed / release blockers
- No full Android 16 source sync; only selected project sync.
- No proprietary blob extraction. India list remains metadata only; no binary blobs were copied.
- No qualified build host. Standard runner is approximately 15 GiB RAM / 86 GiB free disk; project build gate remains 64 GiB RAM / 400 GiB free disk.
- No ROM compilation, flashable ZIP, AVB image validation, boot test or flash.
- VINTF/FCM 6 vs Linux 4.14.357, SELinux, linker/ELF, overlays, kernel/DTB/boot/recovery/partition sizing and generated partition fingerprints remain to be validated.
- Jio IMS/VoLTE/5G, camera, audio, Wi-Fi, Bluetooth, sensors, suspend/resume, encryption, thermal and battery tests remain device-side release gates.
- Daily handset flashing remains prohibited.

## Exact next actions
1. Inspect run `48940705447` after completion; download and inspect both revision manifest and applied-patches artifact.
2. Resolve the vendor fingerprint conflict from exact India stock `vendor/build.prop` and the live handset's two vendor fingerprint properties; only then mark the reconciliation file VERIFIED.
3. On a qualified persistent build host, full-sync the pinned manifest, apply 0001/0002/0003 plus six shared patches, and extract blobs explicitly with `CAMELLIA_INDIA_BLOBS=1`.
4. Verify the 1,280-entry India extraction and eight connectivity hashes; then run lunch, VINTF, SELinux, AVB, linker, generated build.prop and package/signature gates.
5. Do not flash until a real build passes and a spare exact M2103K19I device has a tested stock restore path.


## Run 96 — per-partition identity capture expansion — 2026-12-12
- Expanded both ADB and on-device Termux read-only identity capture helpers to request `ro.product.build.fingerprint`, `ro.product.vendor.build.fingerprint`, `ro.product.mod_device`, `ro.system.build.fingerprint`, `ro.system_ext.build.fingerprint`, `ro.odm.build.fingerprint` and `ro.odm.build.security_patch`, in addition to existing model/HWC/SKU/RSC/product/vendor values. No serial, IMEI, IMSI, ICCID, account or personal file data is requested.
- Repaired the static validation workflow after a malformed intermediate edit. The malformed workflow run `48940883849` had no jobs and failed at workflow parsing; corrected workflow commit `531cd0f143a9ba90fa2fa955194b51b8ab31f27c` then passed run `48940931880`, job `150525462823` — SUCCESS. All shell/patch syntax, manifest checks, product/fingerprint safety gates, India blob/hash gates, capture privacy checks and upstream patch source checks passed.
- Integrated branch workbench run `48940744506`, job `150524829909` — SUCCESS; 4GB and India product patch application checks passed in the disposable device-tree checkout.
- Carry-forward partial selected-project source sync run `48940705447` remained IN_PROGRESS at the latest poll. It has not produced an artifact yet; its sync step is still active. Do not mark it complete until job/artifact results are inspected.
- The vendor fingerprint conflict remains BLOCKED; the new helper captures both `ro.vendor.build.fingerprint` and `ro.product.vendor.build.fingerprint` so the next device capture can resolve runtime-vs-stock partition identity without guessing.


# Run 97 — Independent audit fixes and partial-sync reconciliation — 2026-12-12

## Requested script corrections

1. **Device patch strip-level contract made explicit.**
   - Re-read the actual `tools/camellia-integration.sh` at carry-forward commit `1a0d5dde666153c6aa71a5ae4e76a3debb7f1106`.
   - Important source discrepancy: that checked-in version was already invoking `git apply` from the Android source root `$TOP`, not from `$TOP/device/xiaomi/camellia`. Therefore the correct strip level for its headers `a/device/xiaomi/camellia/...` is `-p1`; `-p4` would only be correct if the command ran with the device-tree directory as its working directory.
   - Replaced three separate implicit-strip-level blocks with one idempotent `apply_device_patch()` helper. It uses `git -C "$TOP" apply --check -p1`, `git -C "$TOP" apply -p1`, and reverse-apply checks with the same `-p1` root-relative contract for patches 0001, 0002 and 0003.
   - Script commit: `0e470c95e427e8bf7cc3687380ce76b93103061e`; final script blob after explanatory comment: `2a7020222aba143583afd1f6a89d4061bb28c44c`.

2. **Duplicate India mod-device assertion removed.**
   - The consecutive duplicate `grep -Fq 'ro.product.mod_device=camellia_in_global'` in `build_tree()` is now a single explicit assertion.

3. **Whitespace validation loop aligned with pinned project assertions.**
   - The `git diff --check` loop now checks all seven projects asserted by `assert_revision`: Bluetooth, Wi-Fi, frameworks/av, FMRadio, hardware/lineage/interfaces, hardware/interfaces and tools/extract-utils.
   - This includes the previously omitted `hardware/lineage/interfaces` and `tools/extract-utils`.

## Static validation and actual patch application

- Extended the existing `.github/workflows/camellia-integration-static-validation.yml`; no new workflow was added.
- The workflow now checks the three device patches against the exact pinned upstream device-tree revision `b66891910372565684035903164a1aadb916cd69`, placed under the same Android source-root path `device/xiaomi/camellia` used by the integration script.
- CI executes `git apply --check -p1`, applies each patch in order, reverse-checks all three with `-p1`, and runs `git diff --check`. It also asserts the script's single mod-device guard, root-relative apply helper and equality between the revision-asserted projects and the diff-check list.
- First test run `48943746306` (#53) failed because the initial CI fixture cloned the device-tree repository at its own root, while the patches intentionally carry full Android-source-root paths. This was a test-fixture path error; the script itself was not executed against that incorrect root. The fixture was corrected to nest the clone at `android-source/device/xiaomi/camellia`.
- Corrected validation run `48943827932` (#56), job `150534839553` — **SUCCESS**. All workflow steps passed. The job log confirms 0001, 0002 and 0003 each passed apply-check, application and reverse-apply check at `-p1`; the script-invariant check, manifest checks, India fingerprint safety gate, regional firmware gate and capture-helper checks also passed. No artifact is expected from this validation workflow.
- Workflow content is retained at blob `f013c539a714c70c46cd847ac08ab54eec31c045`; the final workflow cleanup removed a duplicate fixture `mkdir` line without changing the tested workflow content.

## Run 48940705447 — final result and artifact

- Partial source sync run `48940705447` (#50) is now **SUCCESS**, job `150524703721`.
- Selected-project `repo sync` succeeded, including `tools/extract-utils` at pinned revision `44e3b07397a339c2721c637e40cb73159c78ad46`.
- Job log confirms the 4GB heap patch (0001) passed apply-check and was applied; the India product identity candidate (0002) passed apply-check and was applied; six shared Bluetooth/Wi-Fi/Codec2/FMRadio/sensors patches were applied; the selected patch projects passed the workflow's `git diff --check` loop. The run's existing workflow did not apply patch 0003; the corrected static validation run above verifies 0003 separately.
- Artifact: `camellia-partial-source-integration-review`, ID `16601934950`, GitHub digest `sha256:c227bc9736acf67007dbe9c91a46fc3f6a363f20e9b18bc0500bc882f1dd93ad`.
- Downloaded artifact ZIP SHA-256 independently computed as `c227bc9736acf67007dbe9c91a46fc3f6a363f20e9b18bc0500bc882f1dd93ad` — exact match.
- Artifact contents: `applied-patches.txt` (six shared patches) and `source-sync-revisions.txt` (15 pinned project revisions). It is a small evidence bundle, not a source archive or ROM.
- Run link: https://github.com/Rvkss/PayloadActions/actions/runs/48940705447
- Artifact download expires 2026-12-26 06:20:59 UTC.

## Optional clutter check

- Root `edit-rom-prep.yml.txt` and `.github/workflows/edit-rom-prep.yml.txt` are byte-identical (same blob SHA `de6590daf2be2781b14d9010a3fec8102714958f`).
- Both end in `.txt`, so GitHub Actions does not treat the copy under `.github/workflows/` as an active workflow. They are legacy/inert drafts; left untouched rather than deleting optional files during the requested bug-fix pass.

## Safety state — unchanged

- `INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md` remains `STATUS: BLOCKED`. No vendor fingerprint is hardcoded or approved. Wait for the actual live Run 96 identity-capture output and reconcile it against exact stock `V14.0.6.0.TKSINXM` `vendor/build.prop` and the captured `ro.vendor.build.fingerprint` / `ro.product.vendor.build.fingerprint`.
- Keep camellia stock kernel, boot/recovery, DTBO, vendor, modem, firmware and HAL stack untouched. Do not transplant any beryl hardware partitions or binaries. Stock DTBO MD5 remains `69f38af3796c4b8512eef0aa8910eaeb`.
- HyperOS 3 work remains limited to future static resources and clean-room Android 16 RROs after a vanilla India `lineage_camellia_in-bp4a-userdebug` build boots cleanly.
- 0001 only changes Dalvik heap selection; it does not implement 4GB ZRAM/LMKD tuning. ZRAM/PSI tuning remains a reviewed post-vanilla-boot candidate, not an applied patch.
- No full Android build, flashable ZIP, device boot, Jio VoLTE/5G test or handset flash occurred in these runs. No flashing or bootloader relocking is authorized.

## Next exact action

1. Obtain the live Run 96 identity-capture output and exact stock India `vendor/build.prop`; resolve the vendor fingerprint mismatch without guessing.
2. Keep the vendor fingerprint reconciliation BLOCKED until both evidence sources and the generated Android 16 vendor build.prop agree.
3. Only after a clean vanilla India boot, prepare and review ZRAM/LKMD PSI tuning and compile/verify clean-room RROs with AAPT2/idmap2. Do not flash the daily handset.


## Incidental workflow triggered by the script change

- The script path also matches the existing partial-source-sync workflow trigger. It automatically started run `48943827973` (#53) from the script update.
- Latest poll: still `IN_PROGRESS` at `Sync selected projects`; patch application has not started and no artifact exists yet.
- This run is separate from the already completed historical run `48940705447` (#50) and is not used as evidence for the requested static patch validation. No full ROM build is involved.


## Imported evidence from requested India stock review run 48943375640

- Run `48943375640` (#4), branch `hyperos3-camellia-port`, job `150533383892` (`inspect-ipsec-mon`) — **FAILURE**. This is recorded as evidence only; no branch merge or wholesale import was performed.
- Exact failed step: `Capture ipsec_mon ELF, init and policy evidence without exporting binaries`. The stock vendor filesystem extraction step completed, but the evidence-capture shell step terminated with `syntax error near unexpected token '|'` at generated script line 44 (exit code 2).
- The vendor extraction emitted repeated `Operation not permitted while changing ownership` warnings from `dump_file` / `rdump`; despite those warnings the extract step itself was marked completed. Because the subsequent capture script failed, none of the intended VINTF/IMS/RIL/RSC/SELinux review results can be treated as completed or validated.
- Artifacts: **none** (artifact upload step skipped). Consequently there is no artifact digest to record for this run.
- Run link: https://github.com/Rvkss/PayloadActions/actions/runs/48943375640
- No useful new vendor fingerprint evidence is imported. The India vendor fingerprint reconciliation remains `STATUS: BLOCKED` pending live Run 96 Termux capture output from the actual `M2103K19I` handset and exact stock India `vendor/build.prop`.

## Branch governance

- `hyperos3-camellia-integration-carryforward` is the sole active source of truth for subsequent work.
- No commits, merges, cherry-picks, or edits are to be made on `hyperos3-camellia-next-stage`, `hyperos3-camellia-port`, `hyperos3-camellia-integration-workbench`, `hyperos3-camellia-build-integration`, or `hyperos3-camellia-integrated`.


## Final carry-forward static validation — Run 48944163420 (#59)

- Trigger commit: `38daaf65b74e7a6ccbf962e01ee44652431a7d15`.
- Run `48944163420` (#59), workflow `Camellia integration bundle checks`, job `150535928582` — **SUCCESS**.
- The exact final branch workflow completed all steps successfully: shell/patch syntax; all three device-tree patches checked/applied/reverse-checked with `-p1` at the pinned upstream tree; integration-script invariants; pinned manifest; India product/fingerprint safety gate; India blob/firmware gate; read-only identity-capture helpers; and upstream patch-source checks.
- The job log explicitly reports PASS for all six shared patches (Bluetooth, two Wi-Fi, Codec2, FMRadio and sensors). No artifact is expected from this validation workflow.
- Run link: https://github.com/Rvkss/PayloadActions/actions/runs/48944163420
- The branch remains `hyperos3-camellia-integration-carryforward` as the only active branch. No changes were made to any retired branch.


## Continuation — Run 96 evidence recovery and focused IPsec capture repair

### No-repeat recovery finding
- The read-only Run 96 handset capture is already present in `USER_DEVICE_INDIA_IDENTITY_CAPTURE_2026-12-12.md` (blob `c4fbd1815c707948d956b468378ed92c77ed0b03`). It records model `M2103K19I`, `ro.boot.hwc=India`, SKU `camellia`, `ro.boot.rsc=camelliain`, product fingerprint and vendor fingerprint. Do not ask the user to rerun this same capture.
- This resolves the previously missing HWC/SKU/RSC identity snapshot. It does **not** resolve the vendor fingerprint discrepancy: handset runtime `ro.vendor.build.fingerprint` uses `Redmi/camellia_in/camellia:12/...`, while the extracted stock vendor audit records `Redmi/camellia/camellia:12/...`. Keep the reconciliation **BLOCKED** until the exact extracted stock `vendor/build.prop` line and runtime/vendor property source are compared. No guessed override.
- The capture reports `ro.vendor.mediatek.rsc_name` empty but `ro.boot.rsc=camelliain`; do not infer effective RSC service selection from the empty vendor property. Runtime radio/IMS test remains open.

### Focused India ipsec_mon review repair
- Recovered the complete failed job log for run `48943375640`, job `150533383892`. Vendor filesystem extraction completed; the text-capture shell step failed at generated script line 44 with `syntax error near unexpected token '|'`. Artifact upload was skipped. The extraction emitted ownership-preservation warnings from debugfs, so filesystem ownership metadata is not authoritative; file content and hashes must be evaluated separately.
- Added deterministic Python capture helper `tools/capture-camellia-ipsec-stock-review.py`, commit `47f32db6ed48ddb62bacf7dc2dfd8edb52dbcc43`, blob `8775c0c17c7a825e80f1a3b85ccc2fc82a14101f`. It emits text/metadata only: ipsec_mon ELF header/DT_NEEDED, binary and init-file hashes, India vendor build.prop identity/radio properties, vendor init/SELinux/permissions/VINTF references, and vendor-local DT_NEEDED providers. It does not export vendor binaries.
- Updated `.github/workflows/camellia-ipsec-stock-review.yml` on this branch to call the Python helper and trigger on pushes to the sole active carryforward branch. Commit `cf0b3d92306a6275e3d98413458daa684f34dee3`, blob `ec89f0abdd048beec6f150fc4aa13f2dae6a373d`.
- Added the new Python helper to the existing static validation workflow's `py_compile` check and push-path list. Commit `ead077cccf4a15441701645e9a0652803fc4c831`, workflow blob `cda6381bd595e4d9cdd3c8a7948c800df5faef24`.
- At checkpoint update time, the GitHub connector returned no workflow runs for push commit `ead077cccf4a15441701645e9a0652803fc4c831`; therefore neither the new helper syntax check nor the focused IPsec artifact capture is yet marked PASS. Do not claim the new workflow ran. Check Actions for the carryforward branch; if no run appears, manually dispatch the existing workflow rather than creating a duplicate workflow.
- No source-tree, kernel, vendor binary, firmware, DTBO, boot image, ROM build or phone state was changed by these commits.

### Current status and exact resume point
- Run 96 identity capture: **COMPLETE** (existing evidence; do not repeat).
- India vendor fingerprint reconciliation: **BLOCKED** (exact stock vendor build.prop source comparison remains required).
- Focused IPsec evidence capture repair: **IN PROGRESS** (script/workflow committed; CI/artifact not yet verified).
- Static helper syntax validation: **IN PROGRESS** (added to existing workflow; no run observed yet).
- Previously completed static integration validation run `48944163420` remains valid for its tested commit; do not rerun old tests without a changed-input reason.
- Next resume point: verify the new push-triggered static workflow and focused IPsec workflow on `hyperos3-camellia-integration-carryforward`; inspect the text artifact for exact stock vendor fingerprint, VINTF/IMS/RIL/RSC/SELinux and ELF dependency evidence. Keep fingerprint gate blocked until the stock/runtime mismatch is explained.
- Latest known commit made in this continuation: `ead077cccf4a15441701645e9a0652803fc4c831`.


### CI follow-up — confirmed after checkpoint write
- Static validation run `48944793781` (#60), job `150537934177` — **SUCCESS**. The `Check shell and patch syntax` step passed after adding `tools/capture-camellia-ipsec-stock-review.py` to `python3 -m py_compile`. All previously existing carryforward checks also passed. This is static validation only; no ROM build.
- Focused IPsec stock review run `48944769989` (#5) is now **IN_PROGRESS** on the active carryforward branch. Job `150537858129`: checkout, tool installation, exact India stock firmware download/MD5 verification all passed; stock vendor filesystem extraction is currently running. The Python capture and artifact upload have not started yet.
- Do not start a duplicate IPsec run while #5 is active. Resume by polling run `48944769989`; inspect the resulting text artifact and independently record its artifact digest. The vendor fingerprint remains BLOCKED until that artifact's exact `vendor/build.prop` value is reconciled with the handset capture.
- Static validation run URL: https://github.com/Rvkss/PayloadActions/actions/runs/48944793781
- Focused IPsec run URL: https://github.com/Rvkss/PayloadActions/actions/runs/48944769989

## IPsec stock evidence recovered and helper hardening — 2026-12-12

### Confirmed completed results
- Focused stock review Run #5: `48944769989` SUCCESS; job `150537858129`; URL https://github.com/Rvkss/PayloadActions/actions/runs/48944769989.
- Artifact `16603714919`, `camellia-india-ipsec-mon-focused-review`; GitHub digest and independently downloaded ZIP SHA-256: `b649418a9c781122898756fe691ccfe175b080ee0ade03f4e38255dbe6983e0b`.
- Artifact contains one text/metadata report, not vendor binaries. Exact extracted `vendor/build.prop` SHA-256 `9e54261d70fae45a47b6910a338881fc1f62129493d09414d788137ca46bc74c`; line 17 vendor fingerprint is `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`.
- Existing handset Run 96 capture (do not repeat) records runtime `ro.vendor.build.fingerprint=Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`. The mismatch is now confirmed by exact partition evidence, but source precedence/runtime override is not explained. Keep fingerprint reconciliation BLOCKED; no hardcoded value.
- Same stock vendor build.prop reports `ro.product.vendor.model=M2103K19C` while the live handset's `ro.product.model=M2103K19I`. The device-tree India libinit HWC=India/SKU=camellia mapping remains the intended runtime identity path; do not replace vendor properties blindly.
- `ipsec_mon`: AArch64 Android 12 PIE, 45,824 bytes, SHA-256 `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f`; DT_NEEDED has eight entries. Vendor-local providers found for `libforkexecwrap.so` and `libifcutils_mtk.so`; libcutils/liblog/libc++/libc/libm/libdl not found under vendor and must be checked in system/VNDK namespaces, not called globally missing.
- `ipsec_mon.rc` SHA-256 `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1`; runs as system with net_admin/net_raw/system/misc groups and NET_ADMIN/NET_RAW capabilities.
- Stock vendor VINTF manifest is target-level 5 and declares MTK radio extension instances mtkSlot1/2 and mtkSmartRatSwitch1/2. Vendor properties include md_auto_setup_ims=1, ims_support=1 and dynamic_ims_switch=1. These are configuration evidence only; not Android 16 check_vintf or Jio VoLTE/5G runtime proof.
- Report inspection found NUL bytes because the helper decoded binary `precompiled_sepolicy` as text. This does not invalidate the captured build.prop/ELF/init hashes, but the report format was hardened to skip binary files.

### New commits and changed paths
- `c3a1c8d5acd7bb9aa2c83c0ff324592607dc053c` — `tools/capture-camellia-ipsec-stock-review.py` now skips binary policy databases before text decoding; blob `465859194a8ed3814ef66869193add0e2c0c54b0`.
- `276939ff41c770bd09c9dd6f884c0701e53ab29b` — `.github/workflows/camellia-ipsec-stock-review.yml` now triggers when the helper changes; blob `df19b1b19806ddd3839f650d627213ec8c6b8948`.
- `268dc111abbca3696f763733e4d9a287a9ab44d5` — `hyperos3-camellia/INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md` records exact stock vendor fingerprint, IPsec ELF/init evidence, VINTF and IMS configuration; blob `6cedffac59487f1efbe5d928f31ec5d7cae78a1e`.

### Validation after helper correction
- Static validation Run `48945356837` SUCCESS: https://github.com/Rvkss/PayloadActions/actions/runs/48945356837. It validates the updated helper syntax and the existing static bundle checks.
- Focused IPsec workflow Run #6 `48945396311` is IN_PROGRESS: https://github.com/Rvkss/PayloadActions/actions/runs/48945396311; job `150539900761`. Checkout and tool install passed; exact India stock firmware download/MD5 verification is in progress. No artifact yet. Do not duplicate. Poll this run and inspect its clean text report when complete.

### Exact current statuses
- COMPLETE: Run 96 identity capture (existing file; no repeat); focused IPsec stock evidence Run #5 and artifact; static validation Run #60 and post-fix Run #? (`48945356837`); helper binary-scan correction committed.
- IN PROGRESS: corrected focused IPsec report generation/verification, Run `48945396311`.
- BLOCKED: vendor fingerprint/property-source reconciliation; Android 16 VINTF/SELinux/ELF closure; full Android source sync/build host; exact India blob extraction into canonical source; vanilla build/boot; RRO compilation; Jio IMS/VoLTE/5G and all hardware runtime testing.
- NOT STARTED: full Android 16 build, flashable ZIP, device boot test, release package.

### Next exact resume point
1. Poll Run `48945396311`; if SUCCESS, download artifact and independently SHA-256 it; confirm report has no NUL bytes and compare evidence values.
2. Search the exact stock vendor init/property files for any assignment/override of `ro.vendor.build.fingerprint` and `ro.product.vendor.model`; compare with Run 96 and the India SKU libinit mapping. Do not rerun handset capture unless a specific property is missing.
3. Resolve system/VNDK linker namespace providers for ipsec_mon's non-vendor DT_NEEDED libraries and identify SELinux domain/file_context/service requirements from exact stock text evidence.
4. Update this checkpoint only with actual run/artifact evidence; keep all flash/build gates closed until a qualified build host and clean vanilla India Android 16 build/boot evidence exist.

Safety unchanged: no phone flash, bootloader relock, kernel/DTBO/vendor/modem/firmware transplant, guessed fingerprint, or Jio network claim. Preserve stock camellia hardware stack and require explicit user approval before any handset flashing.

## Resume recovery and no-repeat cross-report reconciliation — 2026-12-12

### Current repository state
- Sole active branch: `hyperos3-camellia-integration-carryforward`.
- Before this checkpoint update, branch HEAD was `21d3cfa29cbfda6d71f5e2bdae0827ee2a12e344`; this checkpoint append creates the next commit.
- No working-tree status is exposed by the GitHub API connector; local dirty/clean state is UNKNOWN. No source-tree build files were modified in this recovery.

### Active workflow poll
- Corrected focused IPsec review Run `48945396311` remains IN_PROGRESS; job `150539900761`; https://github.com/Rvkss/PayloadActions/actions/runs/48945396311.
- On this poll: setup, checkout, tool installation and exact stock firmware download/verification all SUCCESS; stock vendor filesystem extraction IN_PROGRESS; text capture and artifact upload PENDING; no artifact exists yet.
- Do not dispatch another copy. Next action is poll this exact run and inspect its artifact after completion.

### Reused prior source-review evidence — do not repeat these audits
- `RUN32_IPSEC_MON_SEPOLICY_REVIEW_2026-12-12.md` (blob `e310375ca20e056adaa2cd2824cfa2a60dc2721f`): target pinned MediaTek sepolicy already defines `ipsec_mon` domain/exec type, init transition, XFRM/key socket/network capabilities and file_context label; source policy wired through SEPolicy.mk. Daemon/init remain excluded pending exact dependency/runtime need.
- `RUN33_ANDROID16_IPSEC_SOURCE_DEPENDENCY_REVIEW_2026-12-12.md` (blob `3eb4b5cff453fa808e552d974d993e57277892e7`): Android 16 source review Run `48927808347` SUCCESS; artifact `16595844234`, SHA-256 `6421972ab40d0c28906558557678c3fa894f9adce51c64366402145c16aa42c3`. Both vendor-local DT_NEEDED libraries `libforkexecwrap.so` and `libifcutils_mtk.so` already declared in target proprietary list. Android init vendor rc directory and class main lifecycle were already source-reviewed in Run 34; do not redo.
- `RUN35_INDIA_IMS_IPSEC_STARTUP_CHAIN_REVIEW_2026-12-12.md` (blob `5065854ca4a300f3b9dfa372229d56e479ad97bb`): exact stock service stanza and policy relationship reviewed. No direct init/service call chain proves the selected IMS/ePDG implementation consumes ipsec_mon. Keep daemon and rc out of proprietary manifest until direct dependency, linker namespace and compiled policy gates close.
- `RUN36_INDIA_SKU_RSC_UPSTREAM_COMPATIBILITY_REVIEW_2026-12-12.md` (blob `860f3e1f9703df20f2e7d1f8208d826e3c1e7dff`): India HWC=India + SKU=camellia libinit mapping, camelliain RSC, RAT profile and MD1/C2K settings align with handset evidence. Upstream maintainer testing is M2103K19C only; India handset runtime remains unvalidated. Preserve eight India-specific connectivity firmware differences.
- `RUN38_INDIA_BUILD_FINGERPRINT_PRODUCT_VARIANT_REVIEW_2026-12-12.md` (blob `b8f8d4cb4aa8eff22269e995e7dcb22d1a10bd32`) and `RUN39_ANDROID16_PARTITION_FINGERPRINT_GENERATION_REVIEW_2026-12-12.md` (blob `e2a4da7412b15f7dc4e1c0e31a133115a1f4684b`): product fingerprint differs from vendor fingerprint; Android build generation uses partition-specific overrides before common fallback. A dedicated India product target is a proposal only; generated partition build.prop still must be inspected. Do not unify or hardcode the vendor fingerprint.
- `RUN41_ANDROID16_API_LINKER_SOURCE_REVIEW_2026-12-12.md` (blob `01428af7159b971fafd96c331460106397073b4b`): source-only target sync and linkerconfig input review already succeeded (Run `48930872100`, artifact `16598168029`, SHA-256 `4ed417e1b0873c793ad60699061be7fed53e1d1becd59c5a1b81c1504cd78b75`). It did not generate the actual product linker config or resolve symbols. Reuse pinned revisions; do not resync them.
- `ANDROID16_INDIA_IMS_STACK_CROSSCHECK_2026-12-12.md` (blob `c40453ab2e4ab93056be9c0d1cdf23b1d25beb9b`): MediaTek IMS APK/overlay integration already present at source level; India RSC matches stock; ATCI stays excluded; ipsec_mon remains absent from proprietary list; Jio remains NOT TESTED.
- `BUILD_HOST_OPTIONS_2026-12-12.md` (blob `c6373d2db3ec9349f08165f07492d32d302f7850`): standard GitHub runner is under memory/disk requirements. Larger runner or cloud VM needs explicit spending approval; no VM has been provisioned. Do not attempt full ROM build on undersized runner.

### Fingerprint evidence interpretation
- Exact stock vendor/build.prop and handset Run 96 runtime vendor fingerprint mismatch is confirmed (see `INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md`). This does not itself establish a bug: Run 38/39 already distinguish product vs vendor partition identities and Android build property precedence. The exact runtime override/source chain still needs stock init/property source evidence and later generated Android 16 partition build.prop. Keep gate BLOCKED; do not rewrite fingerprint.
- Stock vendor model `M2103K19C` versus handset product model `M2103K19I` is consistent with the documented shared SKU/product-vendor split; preserve dynamic India libinit mapping and verify generated partition values later.

### Status after this recovery
- COMPLETE: previous static validation, source-only Android 16 target sync at pinned revisions, source-level ipsec_mon SELinux/init lifecycle review, India HWC/SKU/RSC source review, product-vs-vendor fingerprint generation source review, MediaTek IMS source integration review, Run 96 handset identity capture, exact India stock firmware audit.
- IN PROGRESS: corrected focused IPsec capture Run `48945396311` (no artifact yet).
- BLOCKED: exact runtime fingerprint override attribution; ipsec_mon direct IMS/ePDG necessity and generated Android 16 linker namespace/symbol closure; full source/build due to no approved >=64GiB RAM/>=400GiB fast-storage build host; India exact-device runtime; vanilla boot; HyperOS integration; Jio IMS/VoLTE/5G.
- NOT STARTED: full Android 16 build, flashable ZIP, device boot, release package.

### Next exact resume sequence
1. Poll Run `48945396311`; download/verify its artifact if successful. If it fails, inspect only the failing step and correct only that issue.
2. Reuse existing Run 31 extracted audit and existing source-review artifacts to search the exact stock init/property source files for any vendor fingerprint/model property assignment; do not repeat firmware extraction or Run 96 capture.
3. If no override is found in available evidence, record the precise unknown source and defer final resolution until a complete build tree or read-only handset property-source capture can answer it.
4. Do not add ipsec_mon binary/rc until direct IMS/ePDG dependency, linker namespace closure and compiled sepolicy gates are proven.
5. Continue only source/review tasks on current branch. Full build host provisioning is BLOCKED pending explicit user spending approval; no paid cloud resource may be created.

Safety: no phone flash, bootloader relock, donor hardware binary transplant, guessed fingerprint, or unverified Jio claim. Preserve stock India kernel/vendor/modem/firmware/HAL/RSC and require explicit approval for any handset flashing.


## Corrected IPsec report verification and NUL-filter fix — 2026-12-12

### Run #7 result and artifact integrity
- Previously active Run `48945396311` completed SUCCESS; job `150539900761`; all seven substantive steps passed. URL: https://github.com/Rvkss/PayloadActions/actions/runs/48945396311.
- Artifact `16604164056`, name `camellia-india-ipsec-mon-focused-review`; GitHub digest: `sha256:e160c94e1acfda86bd5fe2739c13a5599fbbd8887dda912f7b02a2b4c31a8616`.
- Downloaded ZIP independently; SHA-256 exactly matches GitHub digest: `e160c94e1acfda86bd5fe2739c13a5599fbbd8887dda912f7b02a2b4c31a8616`.
- ZIP contains only `ipsec-mon-stock-review.txt` (160,441 bytes; SHA-256 `939923e7d244606bbbf403978ba3ddf1fca72a951214670fa38fb607af695201`); no vendor binary files were uploaded.
- IMPORTANT: independent byte inspection found **3,095 NUL bytes** in that text report. NULs originate from `filesystem/vendor/etc/selinux/precompiled_sepolicy` being emitted in the text scan. The captured ELF, init rc and build.prop hashes/metadata remain independently visible and match earlier Run 5 evidence, but this report is NOT accepted as clean text-only output.

### Root cause and correction
- Inspected the exact helper at commit `c3a1c8d5acd7bb9aa2c83c0ff324592607dc053c`. Its intended binary guard was written as `b"\\0"` (literal backslash + zero), not an actual NUL byte test; therefore the binary policy database was not filtered.
- Corrected `tools/capture-camellia-ipsec-stock-review.py` to test `b"\\x00"` (actual NUL byte) in the first 4 KiB before decoding. Re-fetched the committed helper and verified the source line is `if b"\\x00" in raw[:4096]:`.
- Also corrected `.github/workflows/camellia-ipsec-stock-review.yml`: removed duplicate helper path from push filters and added a hard assertion that the generated report contains no NUL bytes before upload.
- Commits:
  - `84d3e82bcceb436c4c87c8c760c00e564f67bff7` — helper NUL detection fix; helper blob `b8e0f00aa034171f271a7a428b9a843bc0e0e592`.
  - `3cee11d1145dc424a32fb8194425b9257cc40555` — workflow NUL guard and duplicate path cleanup; workflow blob `5435704ddb7a98d8d34766b2b749ead85ddf7841`.
- Branch HEAD verified at `3cee11d1145dc424a32fb8194425b9257cc40555` before this checkpoint append.

### Rebuild validation workflows triggered by the two commits
- Run `48945837092` (run number 8; helper fix commit) is IN_PROGRESS; job `150541337616`; firmware download/MD5 verification was IN_PROGRESS at last poll; no artifact yet. URL: https://github.com/Rvkss/PayloadActions/actions/runs/48945837092.
- Run `48945844596` (run number 9; helper fix plus hard report guard) is IN_PROGRESS; job `150541361569`; tool installation was IN_PROGRESS at last poll; no artifact yet. URL: https://github.com/Rvkss/PayloadActions/actions/runs/48945844596.
- Both were triggered by two sequential commits; neither is duplicated manually. Prefer Run 9 as the authoritative guarded result. Do not start another workflow. Poll both; if Run 9 passes and report has zero NUL bytes, use its artifact as the clean authoritative report. Run 8 may be retained as intermediate evidence only.

### Reused Run 31 evidence — no stock re-extraction required
- Read `RUN31_INDIA_IPSEC_MON_ELF_INIT_REVIEW_2026-12-12.md` and `RUN31_INDIA_STOCK_IMS_RADIO_AUDIT_2026-12-12.md` from the active branch.
- Run 31 already records exact India stock archive MD5 `940393ef3cb6e722b8953ad14247dc16`, successful extraction, 1,280/1,280 proprietary paths resolved, eight India regional connectivity firmware hash differences, India product fingerprint and `camelliain` RSC profile. Preserve all eight firmware differences and the India RSC.
- Run 31 exact `ipsec_mon` ELF SHA-256 `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f` and `ipsec_mon.rc` SHA-256 `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1` match Run #7.
- Run 31 states the init rc has no explicit trigger and does not establish effective startup timing without imported init review. It does not identify an explicit property assignment overriding `ro.vendor.build.fingerprint` or `ro.product.vendor.model`. Therefore exact runtime property source/precedence remains UNKNOWN/BLOCKED; do not infer an override or hardcode a value.
- Run 96 remains the authoritative existing handset capture; do not repeat it.

### Current status after this continuation
- COMPLETE: active branch/checkpoint recovery; Run `48945396311` success and artifact download/digest verification; identification of NUL contamination root cause; helper and workflow guard corrections committed; Run 31 reports re-read and reused.
- IN PROGRESS: guarded clean-report validation Run `48945844596` (preferred); intermediate helper-only Run `48945837092`.
- BLOCKED: fingerprint runtime override attribution; direct IMS/ePDG consumer proof for ipsec_mon; Android 16 generated vendor linker namespace/symbol closure; target policy compile/neverallow; qualified full-build host without spending approval; India handset runtime radio tests.
- NOT STARTED: full Android 16 ROM build, vanilla boot, HyperOS RRO compilation/idmap, flashable ZIP, Jio VoLTE/5G test, release package.
- No phone flash, bootloader change, donor hardware binary transplant, paid host provisioning, or Jio compatibility claim occurred.

### Exact next resume point
1. Poll Run `48945844596` and Run `48945837092`; inspect job conclusions and artifact lists.
2. Prefer Run 9 artifact; download it, compare ZIP SHA-256 to GitHub digest, verify report has **zero NUL bytes**, and compare stock ELF/init/build.prop hashes against Run 31 and Run 5.
3. Inspect Run 31 artifact `16595500893` (and/or stock audit artifact `16594299410` if needed) only for exact init/property text not already surfaced; do not repeat firmware download/extraction or Run 96.
4. Continue with target Android 16 linker namespace provider closure for all eight `DT_NEEDED` libraries, then source-backed direct IMS/ePDG consumer tracing. Do not add `ipsec_mon` or rc to proprietary manifest until direct dependency, linker visibility and compiled policy gates pass.
5. Keep fingerprint unchanged until the exact property source chain is evidenced and later generated Android 16 partition build.prop is inspected.
6. Continue only on `hyperos3-camellia-integration-carryforward`; no wholesale merges, no paid cloud resource, no flash.


## Guarded IPsec validation complete — Runs #8/#9 and reused Run 31 artifact — 2026-12-12

### Run #9 — authoritative guarded validation
- Run `48945844596`, job `150541361569`, SUCCESS; all steps including extraction, text capture, NUL assertion and artifact upload passed.
- URL: https://github.com/Rvkss/PayloadActions/actions/runs/48945844596
- Artifact ID `16604453858`, name `camellia-india-ipsec-mon-focused-review`, GitHub digest `sha256:1342eb59ddc1e76e235248507bedde159a32d2c97d3ba71f4f0549d04bd80754`.
- Downloaded ZIP SHA-256 independently verified as `1342eb59ddc1e76e235248507bedde159a32d2c97d3ba71f4f0549d04bd80754`.
- ZIP contains only `ipsec-mon-stock-review.txt`, 168,341 bytes; report SHA-256 `3edece737eabd7e88edbd48f513ea8a3b0df3a79f0914641b649415ca95de368`; NUL count **0**.
- Stock evidence re-matches prior extraction exactly:
  - `vendor/bin/ipsec_mon`: `fd3b2f16a344061b0147a57de6b08c18d3234e81171654a0673a83130134007f`
  - `vendor/etc/init/ipsec_mon.rc`: `6cca4735245bbcda52f8853f4d4a8e299cfdb334479d450ceb94b7b4f7a4e4d1`
  - `vendor/build.prop`: `9e54261d70fae45a47b6910a338881fc1f62129493d09414d788137ca46bc74c`
- Exact vendor identity remains model `M2103K19C` and fingerprint `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`. This is stock vendor partition evidence, not a runtime override explanation.

### Run #8 — helper-only intermediate validation
- Run `48945837092`, job `150541337616`, SUCCESS; all steps passed.
- URL: https://github.com/Rvkss/PayloadActions/actions/runs/48945837092
- Artifact ID `16604459641`, GitHub digest `sha256:75b5cd0dcf163625944b24de664db9e898ab506ad5f9272c2f9f6098e2fdac99`.
- Downloaded ZIP SHA-256 independently matches `75b5cd0dcf163625944b24de664db9e898ab506ad5f9272c2f9f6098e2fdac99`; report is 168,341 bytes, NUL count 0, SHA-256 `3edece737eabd7e88edbd48f513ea8a3b0df3a79f0914641b649415ca95de368`.
- Run #8 is intermediate helper validation; Run #9 remains authoritative because it additionally enforces the report NUL guard before artifact upload.

### Run 31 archive reused for exact init/property/consumer scan — no re-extraction
- Downloaded existing Run 31 artifact `16595500893`; ZIP SHA-256 independently verified as `ecb061e3a286a04383c5f5f3fda97284d1a9487d244a17f1ed1a804b8b67ab7d`, matching its GitHub digest.
- Inspected existing `india-ims-elf-init-review.txt` and `india-ims-radio-dependency-audit.json` only; no stock firmware extraction was repeated.
- Exact stock `ipsec_mon.rc` content is only:
  `service ipsec_mon /vendor/bin/ipsec_mon`, `class main`, `user system`, groups `net_admin net_raw system misc`, capabilities `NET_ADMIN NET_RAW`; no `disabled`, `oneshot`, explicit property trigger, or service start call appears in that rc.
- Its comment says `ePDG related services (End)`; this is contextual annotation, not proof of a consumer relationship.
- Full retained Run 31 dependency JSON search found stock `ipsec_mon` binary/init, compiled stock vendor CIL policy rules and `netutils_wrapper` permissions to use the daemon's route/XFRM netlink sockets. It did not surface a direct IMS/ePDG init/property/socket call to start or invoke ipsec_mon.
- Run 35's prior conclusion remains valid: a policy interaction boundary exists, but direct selected IMS/ePDG consumer remains unproven. Do not add binary or rc.

### Focused Android 16 linker/provider inventory
- Re-read Run 33, Run 41 and Android 16 India IMS cross-check; no source revision changed, so no resync was performed.
- The exact camellia `device-tree-proprietary-files.txt` currently declares `vendor/lib64/libforkexecwrap.so` and `vendor/lib64/libifcutils_mtk.so` at lines 1290–1291.
- The stock executable's remaining DT_NEEDED names are `libcutils.so`, `liblog.so`, `libc++.so`, `libc.so`, `libm.so`, `libdl.so`; these are Android platform/system libraries by name. Their actual visibility from the generated camellia Android 16 vendor linker namespace and exact symbol/version closure are still **NOT VERIFIED**.
- Run 41 source sync never generated `/linkerconfig/ld.config.txt`; no generated config exists in the evidence reviewed. Do not claim namespace closure based on filenames or generic platform library availability.
- The current product linker config, actual target provider locations/SONAMEs, symbols/versions and namespace links remain a build-time gate.

### Status after this continuation
- COMPLETE: Run #8 and #9 both SUCCESS; both artifacts downloaded and ZIP digests independently verified; Run #9 report has zero NUL bytes and matches all three exact stock hashes; Run 31 artifact independently re-verified and reused; exact init stanza and stock policy/netutils_wrapper relationship reconfirmed; two MTK vendor DT_NEEDED providers confirmed in target proprietary list.
- IN PROGRESS: no IPsec workflow remains active.
- BLOCKED: direct selected IMS/ePDG consumer proof; generated Android 16 vendor linker namespace/symbol closure for all eight DT_NEEDED entries; exact runtime fingerprint property-source attribution; compiled target sepolicy/neverallow; qualified full build host without spending approval; exact India handset radio tests.
- NOT STARTED: full Android 16 build, vanilla boot, HyperOS RRO compile/idmap, flashable ZIP, device boot, Jio VoLTE/5G tests, release package.
- No binary/rc was added to proprietary manifest; no phone flash, bootloader change, donor hardware transplant or paid host provisioning occurred.

### Exact next resume point
1. Keep Run #8/#9 and Run 31 artifacts as final evidence; do not repeat these workflows, stock extraction, Run 96 capture, Run 32–41 source reviews or source sync.
2. Next stock-side task: focused re-analysis of the existing Run 31 dependency JSON for `netutils_wrapper`, ePDG/IMS service names and any references to `ims_ipsec_data_file`; this is metadata-only and may establish whether the policy interaction is more than a generic allow rule. Do not claim direct daemon invocation unless explicit evidence appears.
3. Next target-side task: inspect exact pinned Android 16 linkerconfig generator inputs and camellia product linker configuration source. Identify whether a device-specific `ld.config.txt` or namespace override is defined. Actual namespace/symbol closure must wait for generated product output from a qualified full build.
4. Prepare a non-destructive target sepolicy compile/neverallow validation gate using the already pinned revisions; do not alter policy until an actual compile error or missing mapping is demonstrated.
5. Preserve fingerprint properties unchanged until exact source chain is evidenced. Continue only on `hyperos3-camellia-integration-carryforward`; no paid host, no flash, no donor hardware binary transplant.


## Follow-up source checks after clean Run #9 — device linker config inputs and stock ePDG references

### Stock-side dependency JSON focused re-analysis
- Reused only the already downloaded Run 31 artifact `16595500893`; no firmware extraction was performed.
- Focused scan of the retained `india-ims-radio-dependency-audit.json` reconfirmed:
  - Exact stock `ipsec_mon` and `ipsec_mon.rc` paths and hashes.
  - Compiled stock vendor CIL has `ipsec_mon` domain/exec, XFRM/key socket permissions, `ims_ipsec_data_file` access, and `netutils_wrapper_31_0` access to the daemon's fd, route netlink and XFRM netlink sockets.
  - The retained JSON does not expose a direct ePDG/IMS init/property/socket command invoking `ipsec_mon`; the rc itself only declares the service in class main.
- This is a concrete SELinux interaction boundary but still not direct consumer/call-chain proof. Keep the import decision BLOCKED.

### Exact pinned camellia device-tree linker-input source review
- Reused exact device tree revision `b66891910372565684035903164a1aadb916cd69` from `cristidclxvi/android_device_xiaomi_camellia`; no repo sync or revision change.
- Inspected the exact pinned tree root, `rootdir/etc`, `BoardConfig.mk`, `device.mk`, `lineage_camellia.mk`, `vendor.prop` and init imports.
- No device-specific `ld.config.txt`, `linkerconfig` fragment, `PRODUCT_VENDOR_LINKER_CONFIG_FRAGMENTS` or linker namespace override was found in the inspected device-tree/rootdir source. The rootdir has the normal MT6833 init files; `init.mt6833.rc` imports connectivity/modem/project init files, but does not define a linker namespace.
- `device.mk` sets `PRODUCT_EXTRA_VNDK_VERSIONS := 31` and documents the stock vendor as Android 12 / VNDK 31; its comments say 582 shipped vendor blobs link against VNDK libraries. This is relevant compatibility scaffolding, but it is not proof that all eight ipsec_mon DT_NEEDED entries are visible/resolved in the generated Android 16 vendor namespace.
- The exact camellia proprietary list has only the two MediaTek-specific providers for this executable at lines 1290–1291:
  `vendor/lib64/libforkexecwrap.so` and `vendor/lib64/libifcutils_mtk.so`.
- No generated `/linkerconfig/ld.config.txt` or `ld.config.txt` artifact was found in the reviewed evidence. Therefore the runtime namespace and symbols/versions cannot be certified until a qualified product build generates the config and the exact India stock library providers are available to inspect.
- The shared `lineage_camellia.mk` source still declares global/C identity (`M2103K19C`, TKSMIXM). Existing candidate patch `0002-camellia-india-product-identity.patch` adds a separate `lineage_camellia_in` product, model `M2103K19I`, and removes the inherited global BuildDesc/Fingerprint overrides so Android generates system/product identity. This is a candidate patch and already covered by prior partial integration checks; do not re-audit it. Generated partition build.prop remains unverified until full build.

### Current status after this follow-up
- COMPLETE: guarded Run #8/#9 artifacts and hashes; Run #9 zero-NUL report; Run 31 archive digest verification; exact stock init stanza and stock policy interaction evidence; target device-tree source inspection at pinned revision; no device-specific linkerconfig override found in inspected tree; VNDK 31 input identified; two MTK vendor libraries confirmed in proprietary list.
- IN PROGRESS: none.
- BLOCKED: direct IMS/ePDG consumer proof; generated Android 16 vendor linker namespace/symbol closure; actual target sepolicy compile/neverallow; runtime vendor fingerprint attribution; qualified >=64GiB RAM / >=400GB fast-storage build host pending spending approval; India M2103K19I runtime radio tests.
- NOT STARTED: full Android 16 ROM build, vanilla boot, HyperOS RRO compile/idmap, flashable ZIP, device boot, Jio VoLTE/5G test, release package.
- No product source files or proprietary manifest entries were changed in this follow-up. No binary/rc added, no device flashed, no paid host provisioned.

### Exact next resume point
1. Prepare a focused, reproducible Android 16 target sepolicy compile/neverallow gate using the existing pinned `device/mediatek/sepolicy_vndr`, `system/sepolicy`, camellia device tree and existing `ipsec_mon` policy. The gate must not add the daemon or policy rules; it should validate source/policy compatibility and report missing build prerequisites.
2. For stock direct-consumer proof, inspect only existing Run 31 report/index data and exact India init/service references; if the artifact does not contain the full relevant source, record that as a provenance limitation rather than inventing a call chain or re-extracting.
3. Keep linker closure blocked until the generated Android 16 product linkerconfig and exact provider ELF symbol/version data exist. No custom linker config should be added based solely on static filenames.
4. Keep the India product identity candidate separate from the shared Global/C product; validate generated system/product/vendor build.prop only after a real Android 16 build.
5. Preserve all prior no-repeat rules and safety gates; only work on `hyperos3-camellia-integration-carryforward`, no paid cloud resource, no flashing.


## Independent audit handoff verification — Runs 48945396311 and 48943827973 — 2026-12-12

- Recovered active branch `hyperos3-camellia-integration-carryforward`; before this update its HEAD was `6cf684ac7120de9d5b9a768b3b24b810e58ad399`. No branch switch, merge or device change was made.
- Run `48945396311` (run number 7, focused stock `ipsec_mon` review) is GitHub Actions **SUCCESS**, job `150539900761`; URL https://github.com/Rvkss/PayloadActions/actions/runs/48945396311. Artifact `16604164056`, GitHub digest and independently downloaded ZIP SHA-256: `e160c94e1acfda86bd5fe2739c13a5599fbbd8887dda912f7b02a2b4c31a8616`. Important quality qualification: ZIP contains `ipsec-mon-stock-review.txt` (160,441 bytes) with **3,095 NUL bytes** from the binary `precompiled_sepolicy` scan. Thus workflow status is green, but this artifact is not clean text-only evidence and must not be treated as authoritative for a complete textual policy scan. The later corrected guarded Runs #8/#9 supersede it; Run #9 `48945844596` is the clean authoritative report with zero NUL bytes, artifact `16604453858`, SHA-256 `1342eb59ddc1e76e235248507bedde159a32d2c97d3ba71f4f0549d04bd80754`.
- Run `48943827973` (run number 53, partial Android 16 source sync/integration) is GitHub Actions **SUCCESS**, job `150534839664`; URL https://github.com/Rvkss/PayloadActions/actions/runs/48943827973. Artifact `16604012034`, GitHub digest and independently downloaded ZIP SHA-256: `dd521853ebc782d9b0db39acb9acdc5f5e0022134b5757064fcbaad6da7ae560`. Artifact contains `applied-patches.txt` and `source-sync-revisions.txt`; it records successful application of the 4GB Dalvik profile, India product-identity candidate patch and six shared patches, plus exact synced project revisions. This is disposable partial source sync/apply evidence only—not a full Android 16 sync, product build, ROM build, boot or runtime proof.
- Focused IPsec blocker remains: available stock evidence shows the daemon and SELinux interaction boundary, but does **not** establish a direct IMS/ePDG consumer/call chain for `ipsec_mon`. Do not add its binary/init rc to the proprietary manifest on this evidence alone. No new VINTF, RSC or compiled-target-SELinux failure was demonstrated by Run 7; target policy compile/neverallow remains separately BLOCKED pending the reproducible target gate.
- No donor hardware binary was transplanted; no phone flash, bootloader change or paid build host provisioning occurred.

### Handoff status
- COMPLETE: both requested workflow runs and job logs checked; both artifact ZIPs downloaded; GitHub artifact digests independently matched local SHA-256; Run 53 artifact contents inspected; Run 7 NUL contamination confirmed.
- BLOCKED: direct IMS/ePDG consumer proof for `ipsec_mon`; target Android 16 sepolicy compile/neverallow; generated linker namespace/symbol closure; runtime vendor fingerprint attribution; qualified build host and India handset radio tests.
- No-repeat: do not rerun Runs 48945396311 or 48943827973; do not repeat Run 96 capture, Run 31 stock extraction, Run 32–41 source reviews, or corrected guarded IPsec Runs #8/#9.
- Next resume point: build the non-destructive Android 16 target sepolicy compile/neverallow gate using the exact pinned source revisions and existing policy, without adding daemon/policy rules; in parallel, continue safe static device-tree and HyperOS resource-only compatibility work. Keep all no-flash and spending-approval gates.


## Android 16 SELinux gate preparation — 2026-12-12

- Branch was verified at session start: `hyperos3-camellia-integration-carryforward`, HEAD `b4ff864f062930c4dcc6af96d96c0773ba0cc014`; checkpoint blob `658fd92c5db08b6b9f850960b2f633ddb87436a0`. Work stayed on this branch only.
- Added `tools/camellia-sepolicy-gate.sh` (latest script blob after correction: `247451b725821960f12b623b0a7c0b1f84acbeb4`). It is fail-closed and non-destructive: verifies device tree `b66891910372565684035903164a1aadb916cd69`, vendor sepolicy `b1c50f4903504168e7bd0e32b44c72d139d38d09`, requires an explicitly frozen `SYSTEM_SEPOLICY_SHA`, checks existing policy inputs and India product target, protects policy/BoardConfig inputs, then runs only `m sepolicy`. It does not edit policy, build images or flash.
- Added `hyperos3-camellia/ANDROID16_SEPOLICY_GATE_2026-12-12.md` (latest blob `bea4a3ed4d8a0b9e21985c9648f544f094e61098`) documenting invocation, exit codes and evidence limits.
- Gate is **PREPARED / NOT EXECUTED**. No full Android source tree/build host is available in this session. `system/sepolicy` is branch-tracked in the current manifest rather than pinned to an immutable commit; exact reproducibility remains blocked until its resolved SHA is captured and frozen. No hosted runner or paid build host was started.
- Script explicitly tolerates the already-reviewed India product identity patch files while refusing local changes to device-tree SELinux/BoardConfig and vendor policy inputs. It requires `lineage_camellia_in.mk`, which is introduced by the existing reviewed patch `0002-camellia-india-product-identity.patch`.
- No changes to `ipsec_mon` policy, proprietary manifest, vendor, kernel, DTBO, modem or firmware. Direct IMS/ePDG consumer proof and generated linker closure remain BLOCKED. Fingerprint reconciliation remains BLOCKED pending user-supplied live Run 96 output.
- COMPLETE: branch/checkpoint verified; fail-closed gate script and operating note committed; script corrected to permit the known India product patch without permitting policy-source edits.
- IN PROGRESS: SELinux gate implementation is prepared but awaits a qualified full source tree and frozen `system/sepolicy` SHA.
- BLOCKED: actual `m sepolicy`/neverallow execution; direct IMS/ePDG consumer; generated Android 16 linker namespace/symbol closure; runtime vendor fingerprint attribution; qualified build host and handset radio tests.
- NOT STARTED: full Android 16 ROM build, vanilla boot, HyperOS RRO compile/idmap, flashable ZIP, device boot and Jio VoLTE/5G verification.
- No-repeat: do not repeat Run 96 capture, Run 31 stock extraction, Runs 32–41 source reviews, Runs `48945396311` / `48943827973`, or corrected IPsec Runs #8/#9. Do not create another generic static audit workflow.
- Next resume point: obtain/record the exact resolved `system/sepolicy` SHA from the full LineageOS 23.2 source checkout; run `SYSTEM_SEPOLICY_SHA=<frozen_sha> bash tools/camellia-sepolicy-gate.sh` on a qualified host; archive full log and exact source SHAs. If prerequisites fail, record blocker without altering policy. Then continue safe HyperOS resource-only integration and remaining build dependencies.


## Frozen Android 16 system/sepolicy revision — 2026-12-12 continuation

- Verified starting branch HEAD `8536e8f99f987b5425dcf204161eced7d658d3cc` and checkpoint blob `f8357d8b79508d6a10015a1ef0fda16204106382`.
- Checked the official LineageOS `android` `lineage-23.2` manifest: `system/sepolicy` is project `LineageOS/android_system_sepolicy`, inheriting the `lineage-23.2` default branch.
- Queried the matching upstream repository branch `LineageOS/android_system_sepolicy:lineage-23.2`; observed branch HEAD `885cc500f6078a766d1f6def5ce4c06c55841773`. This exact commit is now frozen in `hyperos3-camellia/local_manifests/camellia.xml` via `extend-project` for path `system/sepolicy`.
- Updated `tools/camellia-sepolicy-gate.sh` to verify this exact expected system policy SHA (`885cc500f6078a766d1f6def5ce4c06c55841773`) in addition to the already pinned camellia device tree and MTK vendor sepolicy revisions. A conflicting optional environment override fails closed.
- Updated `ANDROID16_SEPOLICY_GATE_2026-12-12.md` with the frozen revision and invocation.
- **Actual SELinux compile NOT RUN**: this session has GitHub repository access but no full LineageOS source checkout or qualified 64GB/400GB build host. No claim of `m sepolicy` success or neverallow PASS. Do not dispatch a hosted runner or provision a paid host without explicit approval.
- HyperOS resource-only continuation checked existing Run 93 and Run 43 reports. Run 43 already inspected 87 wallpaper image files (all decoded; 80 JPEG, 7 PNG; 33 mask assets excluded; 63 unique hashes) but found no redistribution/license metadata. Wallpaper integration therefore remains HOLD; no image copied into ROM. Fonts, audio, icons, theme engine and executable donor components remain unapproved.
- No proprietary manifest change, no `ipsec_mon` binary/init addition, no policy rule change, no device/vendor/kernel/DTBO/modem/firmware transplant, no flashing or relock.
- COMPLETE: resolved system/sepolicy upstream branch commit identified and frozen in local manifest; gate updated to verify exact pin; existing wallpaper QA evidence reviewed and correctly retained on licensing hold.
- BLOCKED: actual `m sepolicy`/neverallow execution until full source checkout and qualified build host; direct IMS/ePDG consumer proof; generated Android 16 linker namespace/symbol closure; vendor fingerprint reconciliation pending user's existing Run 96 output being supplied for review; physical M2103K19I/Jio runtime tests.
- NOT STARTED: full Android 16 build, vanilla boot, HyperOS RRO compile/idmap, approved resource packaging, flashable ZIP and device testing.
- No-repeat: Runs `48945396311` / `48943827973`, corrected IPsec Runs #8/#9, Run 31 extraction, Run 96 capture, Runs 32–41 source reviews, Run 43 wallpaper byte QA and Run 93 resource inventory. No new generic static audit workflow.
- Next resume: verify the latest branch/checkpoint; sync the complete source using the pinned manifest; record `system/sepolicy` HEAD and verify it equals `885cc500f6078a766d1f6def5ce4c06c55841773`; run the existing gate on a qualified host and archive its complete log. In parallel, do not copy wallpaper assets until provenance/license evidence is available; continue source-only resource/overlay dependency triage without approving donor executable components.

- Follow-up consistency fix: `ANDROID16_SEPOLICY_GATE_2026-12-12.md` now explicitly documents the frozen `system/sepolicy` SHA and no longer instructs the user to supply an independently chosen revision. Latest documentation blob: `b2f4208bb0b963b5ce195da415377f73114fa786`.


## Continuation verification — 2026-12-12 (current session)

- Verified the only matching active branch is `hyperos3-camellia-integration-carryforward`. GitHub compare confirms branch HEAD is exactly `39b1d2161dd8481878eb53cccbefff15adcd4937` (identical to the supplied latest HEAD; 0 ahead / 0 behind). No branch switch or history rewrite.
- Re-fetched the checkpoint, local manifest, gate script and gate note from that branch. Manifest, script and documentation consistently freeze and require:
  - device/xiaomi/camellia: `b66891910372565684035903164a1aadb916cd69`
  - device/mediatek/sepolicy_vndr: `b1c50f4903504168e7bd0e32b44c72d139d38d09`
  - system/sepolicy: `885cc500f6078a766d1f6def5ce4c06c55841773`
- Existing `tools/camellia-sepolicy-gate.sh` re-inspected. It verifies the three exact revisions and invokes only `m sepolicy` after prerequisites; it does not modify policy rules or flash. No source checkout/build host is attached to this session, so no full repo sync, revision verification inside a synced source tree, or actual `m sepolicy`/neverallow compile was possible. Gate remains PREPARED / NOT EXECUTED; compile remains BLOCKED, not PASS.
- No standard hosted CI runner was repurposed as a full Android build host: its capacity/ephemeral storage is not established as meeting the project's qualified 64 GiB RAM and 400–500 GiB fast-SSD requirements. No paid host was provisioned and no spending approval was assumed.
- Existing static resource evidence was reused, not repeated: Run 43 wallpaper QA and Run 93 resource inventory remain the evidence base. Wallpaper remains HOLD for missing license/provenance; fonts/audio/icons/theme engine remain unapproved. Existing SystemUI/Settings RRO source compatibility review remains source-level only; no overlay compilation/idmap/runtime claim.
- No policy rule, proprietary manifest, ipsec_mon binary/init, vendor, kernel, DTBO, modem or firmware changes. No phone flash or bootloader relock.
- Current statuses: pinned revisions and gate documentation COMPLETE; full source checkout/sync BLOCKED pending qualified host; actual `m sepolicy` BLOCKED / NOT RUN; IMS/ePDG proof BLOCKED; generated linker closure BLOCKED; India fingerprint reconciliation BLOCKED (do not repeat Run 96); wallpaper HOLD; full Android 16 build, vanilla boot, RRO compile/idmap and Jio runtime tests NOT STARTED.
- No-repeat remains: Runs 48945396311 and 48943827973; corrected IPsec Runs #8/#9; Run 31 extraction; Runs 32–41 reviews; Run 43 wallpaper byte QA; Run 93 resource inventory; Run 96 identity capture. Do not create another redundant static audit workflow.
- Exact next step: make a qualified Linux source/build host available (64 GiB RAM, 400–500 GiB fast SSD; no paid provisioning without explicit approval), initialize/sync the full LineageOS 23.2 source using this branch's local manifest, record and verify all three pinned project HEADs, then execute the existing gate and archive its complete log, exact SHAs and result. Until then, do not label SELinux compile PASS; continue only safe source-only dependency work.


## Continuation verification — 2026-12-12 (latest user handoff)

- Verified the only matching active branch is `hyperos3-camellia-integration-carryforward`; GitHub compare against the supplied HEAD reports `identical`, 0 ahead / 0 behind. Exact HEAD remains `9fde214dd5b86131c9829897fde8da30b2591369`. No branch switch, merge, or force update.
- Re-fetched the checkpoint from the active branch; its blob is `e8efd31f840e9b3b89f9e1e8adbefc8a6e37aede`, matching the supplied checkpoint blob `e8efd31f840e9b3b89f9e1e8adbefc8a6e37aede`.
- Re-fetched `local_manifests/camellia.xml` and `tools/camellia-sepolicy-gate.sh`. Both still contain the exact three frozen pins: device tree `b66891910372565684035903164a1aadb916cd69`, MediaTek vendor sepolicy `b1c50f4903504168e7bd0e32b44c72d139d38d09`, and system/sepolicy `885cc500f6078a766d1f6def5ce4c06c55841773`. No pin changed.
- No qualified Linux build host or full LineageOS 23.2 source checkout is attached/available through this GitHub-only session. Therefore no source sync, host-side project HEAD verification, or actual `m sepolicy`/neverallow compile was run. Gate remains PREPARED / NOT EXECUTED; compile remains BLOCKED / NOT RUN, not PASS.
- No new workflow was created or dispatched; no paid host provisioned. Existing Run 43/93 and all listed prior audits were not repeated. No policy, proprietary manifest, ipsec_mon, kernel, DTBO, vendor, modem or firmware changes; no flashing or relock.
- Current next action remains: when a qualified host is made available, full-sync the LineageOS 23.2 tree with this manifest, verify the three project HEADs, run the existing gate only, and archive the complete log and source SHAs. Until then, preserve all blockers and continue only non-redundant, safe source-level work.


## Continuation verification — 2026-12-12 (current handoff from HEAD 40d206e)

- Verified exactly one matching branch: `hyperos3-camellia-integration-carryforward`. GitHub compare against supplied HEAD `40d206ee2990471b92a3a69ca26d27a188d8fecf` reports `identical`, 0 ahead / 0 behind. No branch switch, merge, or force update.
- Re-fetched this checkpoint. Blob SHA is `55b8ed4fb8f6e11fa6c7c9acc5a35aa9b03c28ea`, matching the previously recorded checkpoint blob `55b8ed4fb8f6e11fa6c7c9acc5a35aa9b03c28ea`.
- Re-fetched local manifest and existing SELinux gate. Manifest still pins device/xiaomi/camellia `b66891910372565684035903164a1aadb916cd69`, device/mediatek/sepolicy_vndr `b1c50f4903504168e7bd0e32b44c72d139d38d09`, and system/sepolicy `885cc500f6078a766d1f6def5ce4c06c55841773`. Gate expects the same three exact SHAs and invokes only `m sepolicy` after preflight.
- No qualified Linux build host or full LineageOS 23.2 source checkout is available in this session. No host-side source sync, resolved project HEAD capture, or actual `m sepolicy`/neverallow compile was run. SELinux gate remains PREPARED / NOT EXECUTED; compile remains BLOCKED / NOT RUN, not PASS.
- Existing SystemUI/Settings source-review result remains source-level only; no overlay compile/idmap/runtime evidence. Existing Run 43/93 and all explicitly listed completed audits were not repeated. No new workflow was created or dispatched.
- No paid host provisioned; no policy, proprietary manifest, ipsec_mon, kernel, DTBO, vendor, modem or firmware changes; no flashing or bootloader relock.
- Next resume point unchanged: obtain a qualified host (>=64 GiB RAM and 400–500 GiB fast SSD, without paid provisioning absent approval), full-sync LineageOS 23.2 using this manifest, verify all three pinned project HEADs, run the existing gate only, and archive full logs plus exact SHAs. Until then, preserve all blockers and do only non-redundant safe source-level work.


## Continuation verification — 2026-12-12 (handoff from 8afbcf9)

- Searched the repository for the only active branch name and found exactly one matching branch: `hyperos3-camellia-integration-carryforward`.
- Compared supplied HEAD `8afbcf9a9b051289742cdd9530d00f6977cff8a9` with the active branch. GitHub reports `identical`, 0 ahead / 0 behind; no branch switch, merge, or force update.
- Re-fetched this checkpoint; blob SHA matched `1444e31b4eb3be604c0de92bfd2a7c7969b104f1` before this update.
- Re-fetched `hyperos3-camellia/local_manifests/camellia.xml` and `tools/camellia-sepolicy-gate.sh`. The manifest and gate agree on the frozen revisions: camellia device tree `b66891910372565684035903164a1aadb916cd69`, MediaTek vendor sepolicy `b1c50f4903504168e7bd0e32b44c72d139d38d09`, and system/sepolicy `885cc500f6078a766d1f6def5ce4c06c55841773`.
- No qualified Linux host (minimum 64 GiB RAM and 400–500 GB fast SSD) or full LineageOS 23.2 source checkout is available through this session. Consequently, no full source sync, host-side project HEAD verification, or actual `m sepolicy`/neverallow compile was run. Gate remains PREPARED / NOT EXECUTED; compile remains BLOCKED / NOT RUN, not PASS.
- No paid host provisioned; no new workflow or redundant static audit dispatched; no completed audit repeated. No policy rules, proprietary manifest, ipsec_mon binary/init, kernel, DTBO, vendor, modem, or firmware changed. No flashing or bootloader relock.
- Current status and resume point are unchanged: when a qualified host is available, full-sync LineageOS 23.2 using the pinned manifest, verify all three project HEADs, run the existing gate only, and archive the full log, exact SHAs, and result. Until then, preserve all blockers and do not represent compile or build as passed.
