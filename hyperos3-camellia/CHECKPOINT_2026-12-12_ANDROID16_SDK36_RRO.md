# HyperOS 3 camellia — Android 16 SDK 36 RRO checkpoint (2026-12-12)

## Verified repository state
- Repository: `Rvkss/PayloadActions`
- Active branch: `hyperos3-camellia-integration-carryforward`
- Latest verified code commit: `126095c1477bb365e5ce9f567b5dc156221d8240`
- Previous checkpoint commit: `8ac459916de3539a78373a0b0a25a2502911d2d6`
- Compare: latest code commit is 1 commit ahead, 0 behind the checkpoint.
- Earlier user-supplied HEAD `f36bbe8cf6b59e7fa3a9159f4eb65ac11631d9a0` is now 12 commits behind the latest verified code commit.

## Completed in this continuation
1. Verified existing RRO modules are `vendor: true` in the pinned camellia device tree:
   - SystemUIOverlayCamellia
   - SettingsOverlayCamellia
2. Verified both modules are included in camellia `PRODUCT_PACKAGES` and `PRODUCT_ENFORCE_RRO_TARGETS := *` is set.
3. Verified pinned SystemUI architecture:
   - `CentralSurfacesImpl.createDefaultQSFragment()` chooses `QSFragmentCompose` when `QSComposeFragment.isEnabled()`, otherwise `QSFragmentLegacy`.
   - The Compose selector reads `Flags.qsUiRefactorComposeFragment()`.
   - Aconfig flag `qs_ui_refactor_compose_fragment` says it depends on `qs_ui_refactor`.
   - Compose QS implementation exists at `packages/SystemUI/src/com/android/systemui/qs/composefragment/QSFragmentCompose.kt`.
   - It already composes QuickQuickSettings/QuickSettings scenes, TileGrid, brightness, media and footer actions.
   - Actual effective flag values for camellia's product image remain unverified.
4. Corrected `.github/workflows/camellia-ui-source-overlay-validation.yml` to use Android 16 API 36 and Build Tools 36.0.0:
   - `platforms;android-36`
   - `build-tools;36.0.0`
   - `android-36/android.jar`
   - overlay minSdk/targetSdk 36
   - workflow path filter now includes the workflow file itself, so workflow edits trigger validation.
5. Workflow run `48964042413` — SUCCESS:
   - `source-patch-validation`: SUCCESS
   - `overlay-package-build`: SUCCESS
   - Android 16 SDK 36 package installation succeeded.
   - Both RRO APKs compiled, zipaligned, test-key signed and apksigner-verified.

## Latest RRO artifacts
- Source validation artifact: `16612825311`
  - SHA-256 digest: `181b7a5a92b862456b7c7a0924eb52a64f38c13504a86bbd28cbd169dac9ff4a`
- RRO APK artifact: `16611584968`
  - ZIP digest: `sha256:4a1b342d94a4a8f92bc348d33f6068e99ee655a7654ed26d77aea1c2cc05845a`
- SystemUI RRO APK SHA-256: `6f7052174e01b7e6f12c2f564f9cd709fbb5d9518842ad2a5b6f20be5435e3b6`
- Settings RRO APK SHA-256: `194da203e26c044c6078a35062a0dd4b537c249c3be9949c3efacb60218732c4`
- APKs are still test-key signed. They are vendor RRO modules, not user-installable apps.

## Remaining blockers
- Exact final compiled target `SystemUI.apk` and `Settings.apk` resource tables are not available from the source-only workflow.
- idmap2 has not been run against the final compiled target APKs.
- No final product image has been built/inspected to confirm installed overlay files.
- No OverlayManager activation, resource mapping dump, boot test or handset test.
- No full SystemUI Control Center implementation.
- Do not treat AAPT2 packaging as runtime overlay validation.

## Control Center plan
- First inspect the camellia product's effective values for `qs_ui_refactor` and `qs_ui_refactor_compose_fragment`; do not assume Compose is active.
- If Compose is active, add a project-owned HyperOS Control Center design in the existing Compose QS surface behind an OFF-by-default flag and stock fallback.
- If legacy is active, verify the dependencies before enabling the supported Compose fragment refactor or keep the new implementation behind an isolated fallback.
- Preserve tile host/state, custom tile lifecycle, brightness, media, footer actions, edit mode, privacy indicators, falsing, touch/gesture handling and notification shade coordination.
- Do not replace donor SystemUI.apk or import Xiaomi framework JARs.

## Safety invariants
- No phone flash or install.
- Preserve Jio IMS/VoLTE/5G, camellia kernel/vendor/modem/firmware, telephony and fingerprint resources.
- Exclude beryl hardware/kernel/vendor/modem/firmware partitions.
- Launcher v2.3 artifact `16611092807` remains unchanged; no launcher rebuild.

## Next actions
1. Verify current branch HEAD and this checkpoint.
2. Determine effective QS Compose flag values from the target product configuration/build flags.
3. Inspect Compose viewmodel and scene APIs; create a separate feature-flagged Control Center source design/patch with stock fallback.
4. Continue seeking a way to obtain exact final target APKs and run idmap2. If not feasible without a full Android build, retain the explicit blocker.
5. Keep independent static/source tasks parallel; never flash.
6. At every pause, write a fresh checkpoint and continuation command. Never claim background work.

## Copy/paste continuation command
```text
HYPEROS 3 CAMELLIA — CONTINUE FROM ANDROID 16 SDK 36 RRO CHECKPOINT

Repository: Rvkss/PayloadActions
Active branch: hyperos3-camellia-integration-carryforward
Latest verified code commit: 126095c1477bb365e5ce9f567b5dc156221d8240
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_ANDROID16_SDK36_RRO.md

Do not repeat completed RRO source checks or SDK36 package build. Workflow 48964042413 passed both jobs. Latest artifacts: source validation 16612825311; RRO APKs 16611584968. SystemUI RRO SHA256 6f7052174e01b7e6f12c2f564f9cd709fbb5d9518842ad2a5b6f20be5435e3b6; Settings RRO SHA256 194da203e26c044c6078a35062a0dd4b537c249c3be9949c3efacb60218732c4.

Next: inspect effective camellia QS Compose feature flag values, map the pinned Compose QS APIs and design a new HyperOS Control Center behind an OFF-by-default project flag with stock fallback. Exact final-target idmap2 and product image/runtime tests remain unverified. Do not replace donor SystemUI/Settings/MiuiHome/framework JARs. Do not flash or install on phone. Preserve Jio IMS/VoLTE/5G and camellia hardware partitions. Do not rebuild launcher unless its source changes. Work independent tasks in parallel. At every pause update checkpoint and continuation command. Never claim background work.
```
