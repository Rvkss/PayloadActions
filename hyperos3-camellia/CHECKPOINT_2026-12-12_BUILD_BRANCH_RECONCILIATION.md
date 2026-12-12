# HyperOS 3 camellia continuation checkpoint — build integration branch reconciliation

## Main project and safety boundary
- Device: Redmi Note 10T 5G India, M2103K19I, camellia, MT6833, 4GB RAM.
- Base: LineageOS 23.2 / Android 16. Donor: Redmi Note 14 5G India beryl HyperOS 3 Android 16 OS3.0.303.0.WOQINXM.
- Beryl remains app/resource donor only. Preserve camellia boot/kernel/DTB/vendor/ODM/modem/firmware/HALs and India TKSINXM source. Never flash the daily handset.

## Branch topology now includes a new integration line
At the latest inspection:
- hyperos3-camellia-port: 0d02c8a767019a870ac292386588c66638ff62b7
- hyperos3-camellia-build-integration: 509e0f25c6fd95b6a2618b03f0852bdf2d539831
- hyperos3-camellia-integration-workbench: 95ac3d190f77616c34684b199846da058ba63083
- hyperos3-camellia-next-stage: 7174990f41f61fb84a5b7f32921b607657fd2785
- main: d37be7bdbc37d64b429e0ecb361ec4af97965c14
Comparison port...build-integration: diverged, build-integration ahead 14 / behind 4, merge base be27135f37322997f53cf7e6ea876a47fed70515. The build-integration branch was created from an earlier port checkpoint, so it does not yet contain the latest port checkpoint/UI-review closure. Do not merge wholesale. Preserve both; selectively port the latest checkpoint/report after reviewing exact changes.

## New branch contents and workflow evidence
- `hyperos3-camellia-build-integration` contains the source integration orchestration `tools/camellia-integration.sh`, pinned local manifest, 4GB heap patch, selected shared patch application logic, and read-only device identity/radio capture scripts.
- It also contains `USER_DEVICE_INDIA_IDENTITY_CAPTURE_2026-12-12.md`, documenting exact owner-provided properties: model M2103K19I, device camellia, HWC India, SKU camellia, boot RSC camelliain, product fingerprint Redmi/camellia_in/camellia:13/.../V14.0.6.0.TKSINXM, vendor fingerprint Redmi/camellia_in/camellia:12/.../V14.0.6.0.TKSINXM, vendor SPL 2023-09-01, slot _a, verified boot orange. This resolves identity snapshot evidence but not runtime Jio service.
- Latest workbench validation run 48938042514 on commit 509e0f25c6fd95b6a2618b03f0852bdf2d539831: SUCCESS. Static validation, patch applicability and all pinned source revision checks passed.
- Earlier validation failures 48938021694, 48938024664, 48937980810, 48937974329 were due to shell validation steps referencing identity/radio helper scripts before all those files existed on the intermediate commits. Latest commit added the missing scripts and latest run 48938042514 passes. Do not repeat these already-resolved intermediate failures.
- Shared patch audit run 48937977748: SUCCESS, exact selected patch revisions validated.
- Three partial-source-sync runs were concurrently active due successive push triggers: 48937974410 (commit 39dd89d...), 48938029691 (11d86cb...), and latest 48938042538 (509e0f...). All last observed at 'Sync device and shared source projects in parallel'; no artifact was yet uploaded. Do not launch another source sync; let existing runs finish and use the latest successful run/artifact only. This is partial source sync, not full Android repo sync or ROM build.
- The workbench source-sync workflow only syncs device and selected shared projects; full Android 16 repo sync is still gated by the 64 GiB RAM / 400 GiB free disk build host.

## SystemUI/Settings review closure
- Run 48936973895 completed SUCCESS; artifact 16601172836 downloaded and inspected.
- Exact pins: camellia device tree b66891910372565684035903164a1aadb916cd69; frameworks/base 9267ac4a5fd7a2480466c486f956b5c1698b147d; Settings 252409ee930c9f002fe63f7abc339cb61897e63a.
- Existing source-owned SystemUIOverlayCamellia and SettingsOverlayCamellia target com.android.systemui and com.android.settings, static priority 100. Existing values include config_vibrateOnIconAnimation=true and config_show_smooth_display=true.
- No literal <overlayable> blocks were found in the searched SystemUI/Settings/core resource trees. This is not an overlay permission verdict; AAPT2/idmap and policy validation remain required. The workflow's grep-based name listing is noisy and does not constitute a precise resource ownership map.
- No donor APK/JAR/RRO was copied; no RRO build/idmap/runtime enablement done.

## India-specific blocker confirmed in pinned upstream device tree
- `lineage_camellia.mk` still defaults PRODUCT_MODEL to M2103K19C and BuildDesc/BuildFingerprint to Global TKSMIXM. `proprietary-files.txt` header also defaults to camellian_global M2103K19C/TKSMIXM.
- Runtime libinit has India HWC=India + SKU=camellia -> M2103K19I mapping, but does not automatically convert the product build fingerprint or replace all Global blobs.
- India TKSINXM stock audit resolved 1,280 source paths and recorded eight India-specific Bluetooth/MCU/Wi-Fi firmware hash differences. A dedicated India blob/product source strategy is not yet integrated into the pinned tree.
- Hard block: do not build/release as India using the default Global proprietary blob list. Add dedicated India product identity and region-specific blob manifest, preserve product/vendor fingerprint distinction and exact hashes.

## New script review finding
- `tools/camellia-integration.sh` is guarded by host RAM/disk and checks six shared project revisions before applying patches. `build` also verifies the 4GB heap profile and six patches.
- However, its current vendor check accepts either `vendor/xiaomi/camellia` OR generic `vendor/xiaomi`. That can falsely treat an incomplete unrelated vendor tree as sufficient. Before using build mode, tighten this to require the exact device vendor path and verify the expected proprietary manifest outputs/hashes; keep the build stopped until India blobs are extracted and verified.
- Do not run the build script on current standard Actions runner (about 15 GiB RAM/87 GiB disk); no qualified build host exists/provisioned.

## Exact current status
- UI source review: SUCCESS, artifact 16601172836 inspected.
- ROM extraction Run 93: SUCCESS, artifact 16593696211 exists; do not repeat extraction.
- Workbench validation 48938042514: SUCCESS.
- ROM audit tooling 48938033176: IN PROGRESS at last poll after checkpoint commit.
- Partial source sync latest run 48938042538: IN PROGRESS at last poll; no artifact yet. Earlier duplicate sync runs also active; avoid further triggers.
- Canonical persistent full source integration: NOT COMPLETE.
- India product/blob split: NOT IMPLEMENTED.
- Full Android source sync / full ROM compile / flashable ZIP: NOT STARTED.
- Exact M2103K19I boot, Jio IMS/VoLTE/5G, camera, Wi-Fi/BT, sensors, thermal, encryption, OTA tests: NOT TESTED.

## Next actions
1. Poll only existing partial sync runs and use the latest completed artifact; do not start another sync.
2. Resolve the build-integration branch's 4-commit lag by a controlled file-level update from port; preserve divergence and avoid wholesale merge.
3. Fix the generic vendor directory acceptance check and add exact India blob manifest/hash validation before build mode can run.
4. Implement a dedicated India product target and regional proprietary manifest from the verified TKSINXM audit; do not spoof fingerprints.
5. On a qualified host only: full repo sync, extract India blobs, persist 4GB/six patches, run module tests, VINTF/SELinux/ELF/AAPT2-idmap/AVB checks, then build.
6. Test only on expendable M2103K19I with Jio and proven recovery/stock restore; no daily-phone flash.