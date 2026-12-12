# HyperOS 3 camellia — RRO policy and Control Center checkpoint (2026-12-12)

## Repository state
- Repository: `Rvkss/PayloadActions`
- Active branch: `hyperos3-camellia-integration-carryforward`
- Previous user-supplied HEAD: `f36bbe8cf6b59e7fa3a9159f4eb65ac11631d9a0`
- Latest workflow-verified branch checkout: `00b9d81bd8ee839c05e221923fc657c80493a9a8`
- Compare result: 10 commits ahead of f36, 0 behind.
- Latest validated commit message: `Fix Settings RRO XML patch line count`.

## Verified work found after the previous checkpoint
The earlier checkpoint was stale. These additional commits/workflows already exist and must not be repeated:
1. Added pinned Android 16 source UI patch set:
   - frameworks/base: `9267ac4a5fd7a2480466c486f956b5c1698b147d`
   - packages/apps/Settings: `252409ee930c9f002fe63f7abc339cb61897e63a`
   - device/xiaomi/camellia: `b66891910372565684035903164a1aadb916cd69`
2. Patch `0004-systemui-vendor-overlayable-ui-style.patch` declares 12 SystemUI QS resources under `CamelliaHyperOSStyleSystemUI`, vendor policy.
3. Patch `0005-settings-vendor-overlayable-ui-style.patch` declares 14 Settings visual resources under `CamelliaHyperOSStyleSettings`, vendor policy.
4. Patch `0006-camellia-hyperos-style-rro-resources.patch` updates the existing camellia SystemUI and Settings RROs and sets explicit targetName values. Existing fingerprint sensor coordinates remain unchanged.
5. The source-validation workflow checked the pinned revisions, applied all 3 patches, verified every overlay resource exists in the target resource XML with matching type and is listed in the vendor overlayable policy, checked existing product wiring and fingerprint geometry.

## Verified workflow and artifacts
- Workflow run: `48963578678` — SUCCESS.
- Jobs:
  - `source-patch-validation` — SUCCESS.
  - `overlay-package-build` — SUCCESS.
- RRO APK artifact: `16612127243`, artifact digest `sha256:f7e11f5212367c00dd4c40e036181525c49ae72c27b79e2625cd57761a823a3d`.
- Source validation artifact: `16612092663`, digest `sha256:5682b337769b7abc9634a277db4798704e7e9ab8c5288ebbcc0d3aa13dbe4c1d`.
- SystemUI RRO APK SHA-256: `6f029b2ffcd905a5baef39e5fb1f525649e87d83d13b98f4eb8b6229f1b897cd`.
- Settings RRO APK SHA-256: `4bb72c6bb314e93c1075d6e3c0f0ce217cdb35bbbdd25a0cc6fe32f0a30c892f`.
- APKs are test-key signed. They are not ordinary installable applications and have not been integrated into a full ROM build.

## Important remaining RRO gates
- No idmap2 generation against the final compiled SystemUI.apk and Settings.apk.
- No proof yet from final product images that both RRO APKs land on the vendor partition and satisfy vendor policy at runtime.
- No OverlayManager activation, resource mapping dump, boot test, or device test.
- Standalone AAPT2 compile/link/sign success does not prove runtime overlay activation.
- Android RRO rules require existing target resources and policy compliance; the source checks prove names/types/policy membership at the pinned source XML level, not the final compiled target resource tables.
- Do not enable or flash these overlays on the phone yet.

## Control Center feasibility
- The existing RROs only restyle existing QS/Settings resources; they cannot create a new Control Center hierarchy or interactions.
- The pinned Android 16 source map identifies QSFragmentLegacy, QSPanel, QSContainerImpl, QuickStatusBarHeader, PagedTileLayout and QSAnimator, plus the newer `packages/SystemUI/src/com/android/systemui/qs/panels/` tree.
- Active legacy/new-panel architecture and feature-flag state must be verified from the pinned LineageOS source before implementing anything.
- Feasible direction: separate SystemUI source patch with a new layout/renderer behind an explicit feature flag and stock fallback; preserve QSHost/QSTile lifecycle, brightness, media, privacy indicators, footer actions, gestures, and notification-shade coordination.
- Do not port donor SystemUI.apk or replace framework/SystemUI/Settings/MiuiHome packages wholesale.
- No Control Center implementation has been made yet.

## Safety invariants
- No phone flashing or installation has occurred.
- Keep camellia kernel, vendor, modem, firmware, IMS/RIL, telephony and fingerprint resources intact.
- Keep beryl donor hardware/kernel/vendor/modem partitions excluded.
- Launcher v2.3 artifact `16611092807` remains unchanged; do not rebuild unless launcher source changes.

## Next actions
1. Re-verify branch HEAD before further writes; current known workflow-verified commit is `00b9d81bd8ee839c05e221923fc657c80493a9a8`.
2. Inspect device-tree Soong module definitions and product image partition placement for the two existing RRO modules.
3. Obtain/build exact pinned target SystemUI.apk and Settings.apk only if feasible without a full ROM build; otherwise document why exact idmap2 validation is blocked. Never substitute a synthetic test for final-target idmap validation.
4. Verify SystemUI active QS architecture and feature flags from the exact pinned LineageOS source.
5. Draft a separate feature-flagged Control Center source patch with a stock fallback; do not start a full build until code review and static tests pass.
6. Run source/resource/static tests in parallel where independent. Do not rebuild launcher.
7. At each pause, append a new checkpoint and continuation command with verified commits, runs, artifacts, hashes, gates and blockers. Never claim background work.

## Copy/paste continuation command
```text
HYPEROS 3 CAMELLIA — CONTINUE FROM RRO POLICY + CONTROL CENTER CHECKPOINT

Repository: Rvkss/PayloadActions
Active branch: hyperos3-camellia-integration-carryforward
Latest workflow-verified branch checkout: 00b9d81bd8ee839c05e221923fc657c80493a9a8
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_RRO_POLICY_AND_CC_FEASIBILITY.md

Do not repeat completed work. RRO source patches 0004/0005/0006 and RRO APK builds already passed workflow 48963578678. Artifacts: RRO APKs 16612127243; source validation 16612092663. SystemUI APK SHA256 6f029b2ffcd905a5baef39e5fb1f525649e87d83d13b98f4eb8b6229f1b897cd; Settings APK SHA256 4bb72c6bb314e93c1075d6e3c0f0ce217cdb35bbbdd25a0cc6fe32f0a30c892f.

Next: verify actual RRO module vendor/product partition placement; investigate exact final-target idmap2 validation; inspect active Android 16 QS architecture/feature flags; design a separate feature-flagged SystemUI Control Center source implementation with stock fallback. Do not replace donor SystemUI/Settings/MiuiHome/framework JARs. Do not flash or install anything on the phone. Preserve Jio IMS/VoLTE/5G and camellia hardware partitions. Do not rebuild launcher unless its source changes. Work independent checks in parallel. At every pause update the checkpoint and provide a fresh continuation command. Never claim background work.
```
