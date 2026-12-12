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
