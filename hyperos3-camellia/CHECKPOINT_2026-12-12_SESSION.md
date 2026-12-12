# HyperOS 3 camellia session checkpoint — 2026-12-12

## Project identity / immutable safety boundary
- Device: Redmi Note 10T 5G India, M2103K19I, camellia, MT6833, 4 GB RAM.
- User's stock baseline: MIUI 14 Android 13 V14.0.6.0.TKSINXM.
- Target: LineageOS 23.2 / Android 16, release tag 23.2-20261208.
- Target ZIP expected SHA-256: 01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af.
- Donor: Redmi Note 14 5G India beryl, HyperOS 3 Android 16 OS3.0.303.0.WOQINXM; expected fastboot MD5 d01576a00fce56df137f5bb6e24a164f.
- Beryl is an app/resource donor only. Never use its boot, vendor, odm, modem, firmware, dtbo, vbmeta, kernel or hardware HALs on camellia.
- Do not flash the user's daily handset. No release ZIP is authorized before India SKU test-device gates pass.

## Branches inspected on 2026-12-12
- main
- hyperos3-camellia-port (head 688d06ce87e8e0bc4d4d8afde70057538ef89c8b at inspection)
- hyperos3-camellia-next-stage (head 7174990f41f61fb84a5b7f32921b607657fd2785)
- hyperos3-camellia-integration-workbench (head c5a5db9202da86769a57fefd3787eb6eef0f74df at inspection)
- edit-rom-prep.yml
- launcher-v2.2-test (legacy launcher branch; not the ROM integration target)

## Existing completed evidence — do not repeat without changed inputs
- Android 16 target and HyperOS donor extraction/inventory: run 48920964488, artifact 16593696211 (ROM extraction inventory).
- India stock firmware audit: run 48924247964, artifact 16595500893. Exact India stock archive MD5 verified; 1,280 proprietary source paths resolved; eight India-specific connectivity firmware hash differences preserved.
- India IMS/RSC cross-check: source report ANDROID16_INDIA_IMS_STACK_CROSSCHECK_2026-12-12.md. MediaTek IMS integration is present in target tree; camelliain RSC matches India stock semantically. Runtime Jio VoLTE/5G remains untested.
- India SKU/RSC upstream review: RUN36_INDIA_SKU_RSC_UPSTREAM_COMPATIBILITY_REVIEW_2026-12-12.md. Explicit HWC=India + SKU=camellia libinit row exists; upstream maintainer tested M2103K19C, not M2103K19I.
- India build identity review: RUN38... and RUN39... . Stock product fingerprint is Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys; vendor fingerprint is Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys; vendor SPL 2023-09-01. Product-specific India build target is proposed, not implemented.
- Kernel config/DTB review: KERNEL_SKU_DEFCONFIG_AUDIT_2026-12-12.md and RUN40... . Keep camellian_gl_defconfig provisionally; do not switch to India-EEA by filename. Exact India DTB/boot payload comparison remains open.
- First-wave APK manifest risk: RUN44... . Donor APKs have significantly broader permission/exported component surfaces; none approved.
- Donor overlay triage: RUN47... . 88 overlays reviewed; absent Xiaomi target packages rejected; common Android package overlays still require exact overlayable/resource/idmap review.
- Target native provider baseline: RUN48... . Keep target-native providers as baseline; donor Recorder/Gallery/File Explorer/Theme/Wallpaper apps remain blocked.
- Android 16 API/linker source review: run 48930872100, artifact 16598168029. Source sync complete; focused API and generated linker closure remains incomplete.
- India ipsec_mon source dependency review: run 48927808347 and follow-up run 48927913704; artifacts 16595844234 and 16595149966. ipsec_mon and rc remain out of proprietary manifest pending exact runtime need, generated linker closure, compiled SELinux and M2103K19I IMS testing.
- SystemUI/Settings source review earlier: run 48935465974, artifact 16600067509; source review succeeded. No donor APK/framework/overlay copied; source review alone does not compile RROs or prove idmap/runtime behavior.

## Latest actual CI activity
- Integration workbench validation: run 48936891577 — SUCCESS.
- Shared Android 16 patch compatibility: run 48936891548 — SUCCESS.
- Partial Android 16 source sync/integration: run 48936891572 — SUCCESS.
- Source sync artifact: 16600457231, camellia-partial-source-integration-review.zip.
- That artifact records an ephemeral CI workspace applying the AOSP 4GB Dalvik heap profile and six selected shared patch groups:
  1. Bluetooth A2DP reconnect after profile drop
  2. Wi-Fi country-code chip fallback
  3. Wi-Fi SoftAP share STA channel
  4. Codec2 MTK dequeue-fence leak
  5. FMRadio RDS LP64 struct
  6. Sensors multihal vendor type
- Four additional patches were explicitly deferred (two Bluetooth behavior changes, Wi-Fi configure-chip quirk, LiveDisplay sysfs parameterization).
- IMPORTANT: the CI report shows changes in the ephemeral synced workspace only. They are not yet committed into a reproducible ROM source tree and do not constitute a full ROM build or runtime validation.
- A previous partial source sync run 48936839648 failed; the later run 48936891572 succeeded. Do not rerun the successful run unless inputs changed.
- Current SystemUI/Settings review: run 48936973895 on branch hyperos3-camellia-port, head 688d06ce87e8e0bc4d4d8afde70057538ef89c8b. At checkpoint creation, job source-review was still in progress at exact target/UI source sync; no artifact yet. Check this run before starting another UI review.

## Immediate next steps
1. Poll run 48936973895; inspect its uploaded report and job result. Do not duplicate the UI source sync.
2. Reuse the successful partial-source-sync artifact and its exact pinned revisions. Decide how to persist the 4GB profile and six selected patches reproducibly in the build source; do not claim integration until committed and validated.
3. Resolve India product identity using exact stock partition properties and Android 16 generated build.prop behavior; do not use vendor fingerprint as product fingerprint.
4. Complete India stock ipsec_mon dependency decision: exact daemon necessity, linker namespace/symbol closure, vendor sepolicy compile/neverallow; keep ATCI excluded.
5. Compare exact India stock boot kernel/DTB against pinned camellia prebuilt DTB and boot header layout; preserve current defconfig until evidence supports a change.
6. Build narrow source-owned Android 16 RROs only after the SystemUI/Settings review confirms exact overlayable target, resource type/value and policy; no donor overlay transplant.
7. Full ROM build is currently blocked by runner capacity: measured Actions runner 15 GiB RAM / 86 GiB free disk versus project gate 64 GiB RAM / 400 GiB free disk. Find a qualified build host before claiming full build readiness.
8. Preserve India firmware/vendor/modem/RSC, test on an expendable M2103K19I first, then test Jio VoLTE/5G, IMS/IPsec, camera, sensors, Wi-Fi/BT, thermal, encryption, OTA and recovery.
9. No flashable ZIP or daily-device flash until all release gates pass.

## Status vocabulary
- DONE means evidence/artifact exists for the named static/source/CI task only.
- PARTIAL means evidence exists but dependencies or integration remain open.
- BLOCKED means a stated prerequisite is not met.
- NOT TESTED means no exact-device runtime test.
- CI success is not equivalent to ROM build success, boot success, Jio service success or release approval.


## Follow-up discovered after this checkpoint was first written

- A fresh branch comparison found that `hyperos3-camellia-integration-workbench` is genuinely divergent from the current port branch, not simply a child of it: common base `26cb44469c73bcd306353947f3f1e9c88a82b82e`; current compare shows 77 workbench-only commits and 118 port-only commits.
- The workbench contains valuable partial source-sync/patch-audit/validation workflows and `tools/camellia-integration.sh`; the port branch contains the newer ROM-specific audits. Do not merge either branch wholesale. A selective consolidation onto a fresh branch from the current port head is required.
- Full compare results for all six branches are recorded in `BRANCH_TOPOLOGY_AUDIT_2026-12-12.md`.
- The exact India product and vendor fingerprints differ; the upstream shared product makefile has Global/C defaults and a dedicated India product target is proposed, not implemented. Preserve the stock vendor fingerprint/SPL and verify generated partition build.prop after a real build.
- The upstream tree has only been hardware-tested by its maintainer on M2103K19C; M2103K19I remains untested. Recovery is inside boot.img; do not use unsupported TWRP/OrangeFox flow or relock the bootloader.
