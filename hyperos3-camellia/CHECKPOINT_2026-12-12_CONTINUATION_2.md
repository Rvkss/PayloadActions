# HyperOS 3 camellia continuation checkpoint — 2026-12-12

## Identity and safety boundary
- Target: Redmi Note 10T 5G India, M2103K19I, camellia, MT6833, 4GB RAM.
- Android base: LineageOS 23.2 / Android 16.
- Donor: Redmi Note 14 5G India beryl, HyperOS 3 Android 16 OS3.0.303.0.WOQINXM.
- Donor is user-space/app/resource reference only. Never transplant Beryl boot, vendor, odm, modem, firmware, dtbo, vbmeta, kernel, camera/display or hardware HAL binaries.
- Preserve exact India V14.0.6.0.TKSINXM vendor, modem, firmware and camelliain RSC; keep eight India-specific connectivity firmware files.
- No flashable ZIP and no flash to user's daily handset until full source/build/recovery/India SKU/Jio validation gates pass.

## Branch topology — important correction
Repository: Rvkss/PayloadActions.
Heads rechecked:
- hyperos3-camellia-port: be27135f37322997f53cf7e6ea876a47fed70515
- hyperos3-camellia-integration-workbench: 95ac3d190f77616c34684b199846da058ba63083
- hyperos3-camellia-next-stage: 7174990f41f61fb84a5b7f32921b607657fd2785
- main: d37be7bdbc37d64b429e0ecb361ec4af97965c14
The workbench is a divergent branch from earlier shared history, not a fast-forward child of port. Its checkpoint CHECKPOINT_2026-12-12_1109.md documents 72 workbench-only vs 117 port-only commits at its comparison point and directs selective carry-forward only. Preserve both branches. Do not merge either branch wholesale. Use port as the main report/checkpoint branch and selectively cherry-pick/recreate reusable scripts/patches only after comparing file-level changes.

## Work performed/rechecked in this continuation
1. Re-read the prior port checkpoint, current status, feature triage, source manifests, integration release gate, build host options, workbench status, workbench checkpoint, integration script and 4GB patch.
2. Rechecked completed workbench validation: run 48937644371, head b2180fc46c9eed53fea013e371a68a7bab8e64b7 — SUCCESS. All 9 jobs passed: static validation, exact 4GB patch applicability/lunch target check, and 7 pinned source revision existence checks. No artifact was produced; static/source pin validation only.
3. Rechecked port ROM audit tooling: run 48937609332, head be27135f37322997f53cf7e6ea876a47fed70515 — SUCCESS. Audit scripts compiled and project unit tests passed. No ROM build.
4. Rechecked previous workbench validation: run 48937563898 — SUCCESS, all 9 jobs passed.
5. Rechecked SystemUI/Settings deep review: run 48936973895, head 688d06ce87e8e0bc4d4d8afde70057538ef89c8b remains IN_PROGRESS at last poll. Its only job is still on target/UI source sync; no artifact exists. Do not call it complete and do not duplicate the same workflow while it remains active.
6. Rechecked 4GB Dalvik patch: hyperos3-camellia/patches/0001-camellia-4gb-dalvik-heap.patch changes device/xiaomi/camellia/device.mk from phone-xhdpi-6144-dalvik-heap.mk to phone-xhdpi-4096-dalvik-heap.mk. tools/camellia-integration.sh integrate applies this patch after git apply --check, idempotently, then applies six selected shared patches.
   CI run 48937644371 only verified that the patch applies cleanly and checked the upstream 6144 baseline/lunch target; it did NOT run the full integrate script against a full synced source tree. The patch is not yet committed into a canonical Android source tree.
7. Six shared fixes selected: Bluetooth A2DP reconnect, Wi-Fi country-code chip fallback, Wi-Fi SoftAP channel sharing, MTK Codec2 dequeue-fence leak, FM RDS LP64 structure, MTK sensors vendor-type conversion. Four remain deferred as recorded in SHARED_PATCH_INTEGRATION_DECISIONS.md.
8. Existing partial sync run 48936891572 and artifact 16600457231 remain the last evidence that the 4GB patch and six fixes applied in a disposable CI source workspace. Do not repeat it without changed inputs.

## Still-valid technical decisions
- Android 16 target device-tree pinned revision: b66891910372565684035903164a1aadb916cd69.
- Kernel config: retain camellian_gl_defconfig provisionally; India-EEA config is not proven.
- India SKU runtime libinit HWC=India + SKU=camellia mapping exists, but upstream maintainer tested M2103K19C, not M2103K19I.
- Stock product fingerprint and vendor fingerprint are distinct. Product: Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys. Vendor: Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys. Do not collapse into one value or blindly inherit Global/C metadata.
- India RSC matches stock source; effective runtime selection and Jio IMS/VoLTE/5G are not tested.
- ipsec_mon and rc remain excluded pending exact daemon necessity, generated linker namespace/symbol closure, compiled SELinux and exact handset IMS testing. ATCI excluded.
- Donor APK/JAR/RRO/native files remain review-only/blocked. No wholesale framework transplant.
- Full Android 16 build host gate remains x86_64 Linux, at least 64 GiB RAM and 400 GiB fast free disk. Current GitHub runner around 15 GiB RAM/86 GiB disk is insufficient. No VM/paid runner provisioned.

## Exact next actions
1. Poll run 48936973895 again; inspect report/artifact if it completes.
2. Resolve branch topology through a file-level compare and selectively port the workbench's reusable integration script, 4GB patch and six shared fixes into a clean branch based on current port head. Do not merge wholesale.
3. On a qualified build host, run the idempotent integration script against exact pinned full source; record applied patch commits/diffs and affected module tests. Do not claim source integration before this is done.
4. Complete India product variant/fingerprint generation decision using exact partition property evidence.
5. Complete India IMS/IPsec linker, SELinux and init dependency closure.
6. Finish boot/DTB/partition geometry comparison and recovery/restore plan.
7. Build only after full source sync and exact India proprietary blob extraction; run VINTF, SELinux/neverallow, overlay idmap, ELF/linker, package/signature, partition and AVB gates.
8. Test on an expendable M2103K19I with Jio before any user daily-device flash.

## Status
- Repository/tooling CI: PASS for named workflows.
- Partial source sync: PASS in disposable CI workspace only.
- Full Android source sync: NOT COMPLETE.
- Canonical source patch integration: NOT COMPLETE.
- SystemUI/Settings review run 48936973895: IN PROGRESS, no artifact.
- Full ROM compile/ZIP: NOT STARTED.
- Exact M2103K19I boot/radio/camera/device testing: NOT TESTED.
- Release/flash: BLOCKED.