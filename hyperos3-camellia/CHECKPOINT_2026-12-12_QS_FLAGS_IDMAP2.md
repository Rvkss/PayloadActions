# HyperOS 3 camellia — QS flag and idmap2 investigation checkpoint (2026-12-12)

## Verified branch/checkpoint
- Repository: `Rvkss/PayloadActions`
- Branch: `hyperos3-camellia-integration-carryforward`
- Actual branch HEAD at start of this continuation: `fb586d1ce394fd3563fa4d1817e40f3bebb13850`
- HEAD parent: `126095c1477bb365e5ce9f567b5dc156221d8240`
- Existing checkpoint file SHA: `c5e792a8efef42a68a3e4e72df70bae943e15125`
- The previous user-supplied code HEAD is still the code parent; HEAD itself is the checkpoint-only commit.
- No launcher source changes; no launcher rebuild.

## QS Compose architecture investigation
Pinned source revisions:
- frameworks/base: `9267ac4a5fd7a2480466c486f956b5c1698b147d`
- device/xiaomi/camellia: `b66891910372565684035903164a1aadb916cd69`

Verified:
1. `CentralSurfacesImpl.createDefaultQSFragment()` selects Compose fragment only if `QSComposeFragment.isEnabled()`, otherwise legacy.
2. `QSComposeFragment.isEnabled` calls `Flags.qsUiRefactorComposeFragment()`.
3. `qs_ui_refactor_compose_fragment` aconfig declaration explicitly says it depends on `qs_ui_refactor`.
4. Device tree files `lineage_camellia.mk`, `product.prop`, `AndroidProducts.mk`, `BoardConfig.mk`, and `device.mk` were inspected for explicit `qs_ui_refactor` / `qs_ui_refactor_compose_fragment` overrides; no such device-level setting was found.
5. Therefore the effective values are NOT established. A source declaration and absence of device-level override do not prove runtime values. Need final build's aconfig flag-value protobufs (system/system_ext/product/vendor etc.) or live dumpsys/device flag state. No phone interaction is authorized by the user, so do not inspect or alter the handset.
6. `QSFragmentCompose.kt` uses `SceneTransitionLayout` with existing QuickSettings, QuickQuickSettings and EditMode scenes. The expanded scene currently composes:
   - existing `TileGrid` via `containerViewModel.tileGridViewModel`
   - brightness via existing `BrightnessSlider` and `BrightnessSliderContainer`
   - media via existing media host/viewmodel
   - `FooterActions` via existing footerActionsViewModel
   - edit mode and transition/gesture/expansion coordination.
7. Safe Control Center direction: do NOT implement a separate notification shade or new swipe-routing model initially. Add a new project-owned `camellia_hyperos_control_center` feature flag, default OFF, and replace only the visual composition inside the existing expanded QuickSettings scene when enabled. Keep QQS and EditMode scenes intact. Reuse the existing tile, brightness, media and footer viewmodels; preserve existing lifecycle/listening/falsing/gestures/notification shade callbacks. Legacy fragment remains the fallback when Compose QS is not active. If Compose is not active, leave new CC disabled rather than silently forcing a risky fragment migration.
8. No Control Center source implementation or patch has been committed yet. This is an architecture decision, not a completed feature.

## idmap2 investigation
Official AOSP RRO docs confirm:
- RROs can only replace existing resources.
- When a target defines overlayable groups, overlay manifest must name the correct `targetName`, and resource/policy checks apply.
- AOSP troubleshooting uses idmap dump to inspect the resource mapping; idmap creation/activation is distinct from AAPT2 APK packaging.
- `idmap2` requires the exact target APK resource table and overlay APK, plus the correct fulfilled policy context. Source XML checks alone cannot substitute.
- Current repository workflow only builds overlay APKs and validates patched source; it does not build the final SystemUI.apk / Settings.apk targets or final product image.
- No exact final target APKs or idmap output have been retrieved. No genuine final-target idmap2 pass is claimed.
- Potential route: a matching full target build (or an already-built image from the exact pinned source and product configuration) must provide the exact `SystemUI.apk` and `Settings.apk`; then use the matching Android 16 host `idmap2` binary with target/overlay APKs and the proper vendor policy context. A random AOSP/other-device APK is not an acceptable substitute.
- Do not enable overlays or flash/install them on the phone.

## Existing RRO/CI status retained
- SDK 36 workflow run `48964042413`: SUCCESS, both source-patch-validation and overlay-package-build.
- Source artifact `16612825311`, digest `181b7a5a92b862456b7c7a0924eb52a64f38c13504a86bbd28cbd169dac9ff4a`.
- RRO artifact `16611584968`, ZIP digest `4a1b342d94a4a8f92bc348d33f6068e99ee655a7654ed26d77aea1c2cc05845a`.
- SystemUI RRO SHA256 `6f7052174e01b7e6f12c2f564f9cd709fbb5d9518842ad2a5b6f20be5435e3b6`.
- Settings RRO SHA256 `194da203e26c044c6078a35062a0dd4b537c249c3be9949c3efacb60218732c4`.
- These remain test-key signed build artifacts, not runtime validated.
- Both RRO modules were previously verified vendor:true and included in camellia PRODUCT_PACKAGES.

## Safety invariants
- No handset flash, install, overlay enable, or test performed.
- Preserve Jio IMS/VoLTE/5G, camellia kernel/vendor/modem/firmware, telephony, sensors and fingerprint.
- Exclude beryl hardware/kernel/vendor/modem/firmware.
- Never replace donor SystemUI.apk, Settings.apk, MiuiHome.apk or framework JARs wholesale.
- Launcher v2.3 artifact `16611092807` remains unchanged.

## Next actions
1. Verify branch HEAD and this checkpoint before writing.
2. Determine aconfig values from exact final target build outputs, if obtainable without an unsafe full-device operation. If not, report unknown rather than infer.
3. Draft the new project-owned aconfig flag and Compose content design as a source patch against the pinned frameworks/base revision. Keep it OFF by default and do not force Compose QS on.
4. Add static validation that QQS/EditMode/legacy fallback paths remain present and existing tile/brightness/media/footer viewmodels are reused.
5. Continue seeking exact pinned target APKs/build output and matching host idmap2; do not use surrogate APKs.
6. Commit a checkpoint at each pause; never imply background work.

## Copy/paste continuation command
```text
HYPEROS 3 CAMELLIA — CONTINUE FROM QS FLAG + IDMAP2 INVESTIGATION

Repository: Rvkss/PayloadActions
Branch: hyperos3-camellia-integration-carryforward
Last verified HEAD before this checkpoint update: fb586d1ce394fd3563fa4d1817e40f3bebb13850
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_QS_FLAGS_IDMAP2.md

The branch was verified at fb586d1ce394fd3563fa4d1817e40f3bebb13850, whose parent is code-tested commit 126095c1477bb365e5ce9f567b5dc156221d8240. No source changes since SDK36 RRO CI.

QS Compose selector is Flags.qsUiRefactorComposeFragment(); aconfig says qs_ui_refactor_compose_fragment depends on qs_ui_refactor. No effective device-level override was found in camellia product files, so actual values remain unknown pending exact build flag protobufs/runtime state. Do not assume Compose is active or force-enable it.

Safe CC design: new project-owned OFF-by-default flag, restyle/replace only the expanded QuickSettings scene in existing QSFragmentCompose, preserve QQS/EditMode, tileGridViewModel, brightness, media, footer, gestures/falsing/lifecycle/notification coordination, and retain QSFragmentLegacy fallback. No CC code implementation committed yet.

Exact target SystemUI.apk/Settings.apk and matching host idmap2 are not available. AAPT2 package success is not idmap/runtime validation. Obtain exact pinned target build outputs or keep blocker; never use a random surrogate APK.

RRO workflow 48964042413 passed on SDK36. Source artifact 16612825311; RRO artifact 16611584968. Do not repeat unless source changes. Do not rebuild launcher. Never flash/install/enable overlays on phone. Preserve Jio IMS/VoLTE/5G and camellia hardware. Never replace donor SystemUI/Settings/MiuiHome/framework JARs wholesale. At each pause update checkpoint and continuation command; never claim background work.
```
