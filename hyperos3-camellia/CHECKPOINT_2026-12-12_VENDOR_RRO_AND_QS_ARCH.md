# HyperOS 3 camellia — vendor RRO placement and QS architecture checkpoint (2026-12-12)

## Verified repository position
- Repository: `Rvkss/PayloadActions`
- Active branch: `hyperos3-camellia-integration-carryforward`
- Latest workflow-verified branch checkout before this checkpoint: `00b9d81bd8ee839c05e221923fc657c80493a9a8`
- Prior checkpoint commit: `2a20acb20262440ff69b2f6bdc5a67cce7b07fe2`
- RRO source/build workflow: `48963578678` — SUCCESS.
- Do not rebuild launcher v2.3 or repeat RRO source patch/AAPT2 jobs.

## New verification: RRO partition placement
Inspected the exact pinned camellia device tree `b66891910372565684035903164a1aadb916cd69`:
- `rro_overlays/SystemUIOverlayCamellia/Android.bp`: `runtime_resource_overlay { name: "SystemUIOverlayCamellia", vendor: true }`.
- `rro_overlays/SettingsOverlayCamellia/Android.bp`: `runtime_resource_overlay { name: "SettingsOverlayCamellia", vendor: true }`.
- `device.mk` includes both modules in `PRODUCT_PACKAGES` under the Runtime Resource Overlay section.
- `PRODUCT_ENFORCE_RRO_TARGETS := *` is present.
Conclusion: both existing RRO modules are explicitly vendor modules and are included in the camellia product package list. This is consistent with the new target policies using `type="vendor"`. Final product-image inspection is still required to confirm actual built partition contents.

## New verification: active Quick Settings implementation path
Inspected exact pinned frameworks/base revision `9267ac4a5fd7a2480466c486f956b5c1698b147d`:
- `CentralSurfacesImpl.createDefaultQSFragment()` selects `QSFragmentCompose` when `QSComposeFragment.isEnabled()`; otherwise it selects `QSFragmentLegacy`.
- `QSComposeFragment.isEnabled` reads `Flags.qsUiRefactorComposeFragment()`.
- Aconfig declaration `qs_ui_refactor_compose_fragment` describes the Compose QS fragment and notes dependency on `qs_ui_refactor`.
- The Compose implementation is `packages/SystemUI/src/com/android/systemui/qs/composefragment/QSFragmentCompose.kt`.
- The legacy implementation is `packages/SystemUI/src/com/android/systemui/qs/QSFragmentLegacy.java`.
- Compose implementation already owns QuickQuickSettings/QuickSettings scenes, tile grid, brightness, media, footer actions, edit mode and touch/gesture coordination.
- The aconfig file also declares `qs_new_tiles`, a separate tile implementation flag; do not confuse it with the Compose fragment selector.
- The actual effective flag values for the camellia product build have NOT yet been inspected. Do not assume Compose or legacy is active.

## Recommended Control Center approach
- Prefer modifying the existing `QSFragmentCompose` Compose surface if the camellia build enables it; otherwise explicitly enable the supported Compose QS refactor only after dependency and regression review, or add the new implementation with stock legacy fallback.
- Add a project-owned HyperOS Control Center feature flag, default OFF, with stock QS fallback.
- Keep existing QS tile host/state, brightness controller, media, footer actions, custom tile lifecycle, privacy indicators, falsing, gestures, notification shade callbacks and edit-mode support.
- Do not replace SystemUI.apk, import Xiaomi donor framework dependencies, or split the notification/control shade gestures until source architecture and product behavior are mapped.
- The current RRO only changes visuals; it does not create this behavior.

## Remaining RRO release gates
- Final compiled target `SystemUI.apk` and `Settings.apk` resource tables are not available from the source-only workflow.
- idmap2 has not been generated against those final target APKs.
- No OverlayManager activation, final product-image partition inspection, boot test or device test.
- Existing artifacts remain:
  - RRO artifact `16612127243`, digest `sha256:f7e11f5212367c00dd4c40e036181525c49ae72c27b79e2625cd57761a823a3d`.
  - Source validation artifact `16612092663`, digest `sha256:5682b337769b7abc9634a277db4798704e7e9ab8c5288ebbcc0d3aa13dbe4c1d`.
  - SystemUI RRO SHA256 `6f029b2ffcd905a5baef39e5fb1f525649e87d83d13b98f4eb8b6229f1b897cd`.
  - Settings RRO SHA256 `4bb72c6bb314e93c1075d6e3c0f0ce217cdb35bbbdd25a0cc6fe32f0a30c892f`.

## Safety invariants
- No device flash/install.
- Preserve Jio IMS/VoLTE/5G, camellia kernel/vendor/modem/firmware, telephony, sensors and fingerprint resources.
- Exclude beryl hardware/kernel/vendor/modem partitions.
- Launcher v2.3 artifact `16611092807` remains unchanged.

## Next actions
1. Verify current branch head and this checkpoint.
2. Inspect the camellia product's effective aconfig/DeviceConfig values for `qs_ui_refactor` and `qs_ui_refactor_compose_fragment`; establish which fragment is active.
3. Inspect the pinned Compose QS viewmodel interfaces and scene transitions, then draft a separate feature-flagged visual/interaction design with OFF-by-default fallback.
4. Continue searching for a feasible way to build exact target APKs and run idmap2; if unavailable without a full ROM build, retain the explicit blocker.
5. Add static tests for partition placement and the feature-flag fallback. Run independent source checks in parallel.
6. At each pause, update a checkpoint and provide a new continuation command. Never claim background work.

## Copy/paste continuation command
```text
HYPEROS 3 CAMELLIA — CONTINUE FROM VENDOR RRO + QS ARCHITECTURE CHECKPOINT

Repository: Rvkss/PayloadActions
Active branch: hyperos3-camellia-integration-carryforward
Latest workflow-verified branch checkout: 00b9d81bd8ee839c05e221923fc657c80493a9a8
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_VENDOR_RRO_AND_QS_ARCH.md

RRO modules are verified vendor:true and included in camellia PRODUCT_PACKAGES. Source patch/resource validation and AAPT2 package/signing workflow 48963578678 passed. Do not repeat it. Exact final-target idmap2, OverlayManager activation, final product-image inspection and device testing remain unverified.

The pinned SystemUI selects QSFragmentCompose when QSComposeFragment.isEnabled() (Flags.qsUiRefactorComposeFragment()), otherwise QSFragmentLegacy. The effective camellia flag values are not yet known. Next inspect product flag values, then design a new HyperOS Control Center path behind a project-owned OFF-by-default feature flag and stock fallback. Preserve tile host/state, brightness, media, footer, custom tiles, privacy, gestures, falsing and notification coordination. Do not replace donor SystemUI/Settings/MiuiHome/framework JARs. Do not flash or install on the phone. Preserve Jio IMS/VoLTE/5G and camellia hardware partitions. Do not rebuild launcher unless its source changes. Work independent checks in parallel; at every pause update checkpoint and continuation command; never claim background work.
```
