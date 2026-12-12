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


---

## Continuation update — 2026-12-12 (Control Center source patch + target image search)

### Verified repository state
- Branch at start of this update: `hyperos3-camellia-integration-carryforward`
- Latest verified branch HEAD before this checkpoint commit: `f6ed1eec5901a056c6a9ac7b182e51541f5555b2`
- Last code-tested baseline remains `126095c1477bb365e5ce9f567b5dc156221d8240`.
- Commits after baseline have been checkpoint/patch/workflow-only; no launcher source change and no launcher rebuild.
- Control Center patch: `hyperos3-camellia/patches/0007-camellia-hyperos-control-center-compose.patch`.
- Source validation workflow: `.github/workflows/camellia-ui-source-overlay-validation.yml`.

### Control Center patch authored (not yet source-validated or compiled)
- Pinned source target: `LineageOS/android_frameworks_base` revision `9267ac4a5fd7a2480466c486f956b5c1698b147d`.
- Adds a project-owned aconfig flag `camellia_hyperos_control_center` with no ENABLED state (default disabled).
- Only switches the visual composition used inside the already-existing expanded `QuickSettingsLayout` branch when the new flag is true.
- Does not enable `qs_ui_refactor_compose_fragment`, change CentralSurfaces scene selection, or replace the legacy QS fragment.
- Keeps the existing QuickQuickSettings, EditMode, tileGridViewModel, brightness slider viewmodel, media host and footer actions paths.
- Reuses the current QS scene/lifecycle/gesture/falsing/notification-shade coordination; it does not add a separate shade gesture model.
- New visual layer uses rounded Surface containers around existing brightness, tile and media slots. This is an initial HyperOS-inspired layout, not a complete Xiaomi Control Center port.
- Stock fallback remains the original `QuickSettingsLayout` branch when the new flag is false, and `QSFragmentLegacy` remains the existing fallback when Compose QS is inactive.
- Workflow sparse checkout now includes SystemUI aconfig and `CentralSurfacesImpl.java`; it applies patch 0007 and greps the fallback/viewmodel invariants.

### CI result and current validation truth
- Workflow run `48964843252`: overlay-package-build passed; source-patch-validation failed because the initial 0007 unified diff had invalid context/hunk ranges.
- Workflow run `48964899080`: overlay-package-build SUCCESS; source-patch-validation FAILED with `corrupt patch` at line 177.
- Corrected the aconfig blank-line context and final QS hunk range after inspecting the exact pinned source lines. Latest patch commit is included in branch HEAD `f6ed1eec5901a056c6a9ac7b182e51541f5555b2`.
- A fresh workflow run for this corrected HEAD has NOT yet been observed. Do not claim patch apply, Kotlin compilation or Control Center build success until a new run passes.
- SDK36 RRO APK job remains independently successful; this does not validate final-target idmap2 or runtime activation.

### Exact target APK / idmap2 investigation
- Found public LineageOS 23.2 camellia release `23.2-20261208`; release asset `lineage-23.2-20261208-UNOFFICIAL-camellia.zip` is 1,071,334,215 bytes.
- Release device-tree tag resolves to `b66891910372565684035903164a1aadb916cd69`, matching the pinned camellia device-tree revision.
- However, the public release build instructions use the moving `lineage-23.2` manifest branch for shared projects and do not publish a `repo manifest -r` proving that the release used the exact pinned `frameworks/base` revision `9267ac4a5fd7a2480466c486f956b5c1698b147d` and Settings revision `252409ee930c9f002fe63f7abc339cb61897e63a`.
- Therefore that release ZIP is a candidate source for target APK extraction, NOT yet an acceptable exact final target for idmap2. Do not use it as a surrogate until the shared source revisions/build identity are verified.
- The release ZIP has not been downloaded or unpacked; no target SystemUI.apk/Settings.apk obtained.
- AOSP RRO docs: https://source.android.com/docs/core/runtime/rros and https://source.android.com/docs/core/runtime/rro-troubleshoot
- idmap2 source documents `create` inputs `--target-apk-path`, `--overlay-apk-path`, `--idmap-path` and policy selection. Use matching Android 16 host binary and vendor policy; then `idmap2 dump --idmap-path ...`. Never use `--ignore-overlayable` for acceptance validation.
- Final-target idmap2 remains BLOCKED pending exact compiled target APKs and matching host tools.

### Effective QS flags
- Effective values of `qs_ui_refactor` and `qs_ui_refactor_compose_fragment` remain UNKNOWN because no final target image aconfig flag-value protobuf or authorized live runtime state is available.
- Absence of product-level overrides is not proof of effective runtime values.
- New `camellia_hyperos_control_center` flag is independent and default OFF; it must not be used to force Compose QS on.

### Safety invariants
- No handset interaction, install, overlay activation or flash performed.
- Preserve India M2103K19I identity, Jio IMS/VoLTE/5G, camellia kernel/vendor/modem/firmware, sensors and fingerprint.
- Exclude beryl hardware/kernel/vendor/modem/firmware.
- Never wholesale-replace donor SystemUI.apk, Settings.apk, MiuiHome.apk or framework JARs.
- Launcher v2.3 artifact `16611092807` remains unchanged.

### Next actions
1. Verify current branch HEAD and latest workflow runs before further writes.
2. Get a fresh source-patch-validation run for the corrected 0007 patch; fix any remaining apply/static-check errors.
3. After source patch passes, add/perform Android 16 SystemUI module compilation in a suitable source build environment; do not call static grep a compile.
4. Establish exact source manifest identity for any candidate release image before extracting target APKs. If not provable, keep the final-target idmap2 blocker.
5. Obtain final product aconfig flag values from the matching image, or keep effective QS flags unknown.
6. At every pause update checkpoint and continuation command. No flashing.


---

## Continuation update — latest verified state

### Branch and source validation
- Active branch: `hyperos3-camellia-integration-carryforward`
- Latest verified branch HEAD before this checkpoint update: `ac45e3eacdd7334a93a6fefdc77772627777f10d`
- Latest source patch validation workflow: `48966228994`
- In that run, `source-patch-validation` and `overlay-package-build` passed. The `final-target-idmap2` job is still in progress.
- Source patch 0007 now passes apply/static validation with:
  - OFF-by-default `camellia_hyperos_control_center` aconfig flag (with required `bug: "<none>"` metadata).
  - Existing Compose QS fragment path only; original stock `QuickSettingsLayout` remains the false-flag branch.
  - Existing brightness/tile/media/footer components reused.
  - Media card shown only when `viewModel.qsMediaVisible` is true; no blank media card when hidden.
  - Existing QQS, Edit Mode, tile grid viewmodel, brightness slider viewmodel, media host and footer integration retained.
- Static source checks also verify `QSComposeFragment.isEnabled()` reads `Flags.qsUiRefactorComposeFragment()`, and `CentralSurfacesImpl` still selects `QSFragmentLegacy` as fallback.
- This is source apply/static validation only. No full SystemUI/Kotlin Android build has been completed.

### QS flag gate findings from pinned source
- In pinned `frameworks/base` revision `9267ac4a5fd7a2480466c486f956b5c1698b147d`, `QSComposeFragment.isEnabled()` directly checks `Flags.qsUiRefactorComposeFragment()`.
- `CentralSurfacesImpl.createDefaultQSFragment()` selects `QSFragmentCompose` when that check is true and `QSFragmentLegacy` otherwise.
- `SceneContainerFlag` is a separate flag backed by `Flags.sceneContainer()`; it is not the direct QS fragment selector in this pinned path.
- The description on `qs_ui_refactor_compose_fragment` mentions `qs_ui_refactor`, but the pinned fragment selector does not directly check that parent flag. Do not infer a parent runtime dependency from the description alone.
- Actual target-image flag values remain pending extraction/decode. The OTA image cannot show later `/data` DeviceConfig/aconfig overrides, so report image defaults separately from live runtime values.

### Final target extraction / idmap2 workflow
- Candidate release: LineageOS 23.2 camellia `23.2-20261208`.
- Release asset: `lineage-23.2-20261208-UNOFFICIAL-camellia.zip`, 1,071,334,215 bytes, expected SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`.
- Candidate device-tree revision `b66891910372565684035903164a1aadb916cd69` matches the pinned camellia device-tree revision. The `frameworks/base` and Settings branch heads as of 2026-12-08 also match the pinned revisions recorded above. The release does not publish a full `repo manifest -r`, so keep its source-sync identity as a strong match, not a cryptographic manifest proof.
- Workflow job now:
  1. Downloads and SHA-256 verifies the release ZIP.
  2. Uses `payload-dumper-go@latest` to extract system/system_ext/product/vendor partitions.
  3. Handles ext2/ext3/ext4 and EROFS images.
  4. Uses root-readable partition search/copy to extract exact `SystemUI.apk` and `Settings.apk`.
  5. Copies `aconfig_flags.pb` files and decodes them with the pinned LineageOS aconfig proto schema.
  6. Boots Android 16 API 36 emulator and runs `idmap2 create` and `idmap2 dump` for both RRO APKs with `--policy vendor`.
  7. Uploads target APKs, aconfig dumps and idmap outputs even if a later validation step fails.
- Previous attempts exposed and fixed: invalid payload-dumper-go version pin, ext4 images identified by `file` as ext2, and root-only partition file permissions.
- Latest run `48966228994`: emulator/tool setup passed; release download/verification step is currently in progress. No target APKs, aconfig flag values or idmap2 results have yet been confirmed from this run.
- Do not call idmap2 successful until both SystemUI and Settings idmap creation and dumps pass against extracted target APKs.
- `--policy vendor` validates the vendor overlayable policy mapping; it does not prove OverlayManager install path, signing, activation or handset runtime behavior.

### No-device safety
- No phone install, overlay activation, recovery operation or flash has been performed.
- Preserve M2103K19I India identity, Jio IMS/VoLTE/5G and all camellia-specific kernel/vendor/modem/firmware/hardware configuration.
- Never wholesale-replace donor SystemUI.apk, Settings.apk, MiuiHome.apk or framework JARs.
- Launcher source remains unchanged; no launcher rebuild.

### Next continuation command
```text
HYPEROS 3 CAMELLIA — CONTINUE
Repository: Rvkss/PayloadActions
Branch: hyperos3-camellia-integration-carryforward
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_QS_FLAGS_IDMAP2.md

First verify current branch HEAD and read this checkpoint.
Do not repeat source-patch validation 48966228994; it passed.
Monitor final-target-idmap2 in workflow run 48966228994.
If extraction succeeds, inspect SystemUI.apk/Settings.apk SHA256 and decoded aconfig flag values, especially qs_ui_refactor_compose_fragment and scene_container.
Then verify both idmap2 create/dump outputs. Do not claim runtime activation or Kotlin full build.
If the workflow fails, inspect exact failing step/logs and fix only that issue.
Continue modular Android 16 integration. Preserve stock QS fallback, Jio IMS/VoLTE/5G and camellia hardware. Never flash the phone.
Update this checkpoint at every pause. Never claim background work.
```


---

## Continuation update — target image partial extraction and QS flag finding

### Latest branch state
- Latest verified HEAD before this checkpoint update: `a65122d61a8568e5ef18e0adb79e0a0a22794a2d`.
- Source patch validation still passes in workflow run `48966228994` (`source-patch-validation` SUCCESS; `overlay-package-build` SUCCESS).
- Final-target job in run `48966228994` failed only at Settings APK discovery; the release download/checksum verification and SystemUI extraction succeeded.
- Target artifact `16613437472`: `camellia-final-target-idmap2-api36`.

### Exact target data extracted
- Release ZIP SHA-256 was verified against the published checksum.
- Extracted target `SystemUI.apk` from `system_ext/priv-app/SystemUI/SystemUI.apk`.
- SystemUI target APK size: 41,154,522 bytes.
- SystemUI target APK SHA-256: `5098896c38c4dfd555a8e92db173ca2517bfda74b06eaaefe2451f2de2d927fc`.
- No `Settings.apk` was found by the initial exact filename/package scan. Do not invent or substitute a Settings target APK.
- Artifact contains:
  - `SystemUI.apk`
  - `aconfig/system_ext-aconfig_flags.pb` (69,827 bytes)
  - `aconfig/product-aconfig_flags.pb` (0 bytes)
  - `aconfig/vendor-aconfig_flags.pb` (0 bytes)
- No nonempty `system/etc/aconfig_flags.pb` was extracted.

### Effective QS Compose flag finding (clean image defaults)
- Decoded the nonempty target `system_ext-aconfig_flags.pb` using the matching `android.aconfig.parsed_flags` wire schema.
- It contains 171 flags, including Settings/Launcher3 flags, but no `com.android.systemui` QS Compose flag and no `scene_container` flag.
- No target-image entry for `qs_ui_refactor_compose_fragment` was found in the extracted nonempty partition flag values.
- Pinned source selector is confirmed: `QSComposeFragment.isEnabled()` directly checks `Flags.qsUiRefactorComposeFragment()`; `CentralSurfacesImpl.createDefaultQSFragment()` selects `QSFragmentLegacy` when the Compose gate is false.
- AOSP feature-launch flags default to DISABLED unless enabled through a release configuration. See https://source.android.com/docs/setup/build/feature-flagging/set-values and https://source.android.com/docs/setup/build/feature-flagging/flip-a-flag
- AOSP reads partition aconfig defaults from `/system/etc/aconfig_flags.pb`, `/system_ext/etc/aconfig_flags.pb`, `/product/etc/aconfig_flags.pb`, and `/vendor/etc/aconfig_flags.pb`; system-server overrides can additionally come from `/data/system/users/0/settings_config.xml`. See https://android.googlesource.com/platform/frameworks/base/+/5ef07d42e4213fae76296e4edb406e2b935dbc7a/core/java/com/android/internal/pm/pkg/component/AconfigFlags.java
- Conclusion for the clean release image: Compose QS is NOT shown as enabled by the extracted partition defaults; treat `qs_ui_refactor_compose_fragment` as disabled unless a matching release-config or live `/data` override proves otherwise. The OTA does not contain the live data partition, so do not claim live-device effective values.
- `scene_container` is a separate architecture flag, not the direct QS fragment selector in this pinned source.
- New `camellia_hyperos_control_center` flag remains default OFF. Even if Compose QS is later enabled, the custom visual layout remains on the stock branch until this project flag is enabled.

### Settings discovery and SystemUI idmap follow-up
- Workflow now searches all APKs (case-insensitive and following symlinks) by manifest package `com.android.settings`, rather than assuming a filename `Settings.apk`.
- SystemUI idmap is now independent: it can run against the extracted SystemUI target APK even if Settings target APK remains unresolved.
- Settings idmap is conditionally skipped, with explicit diagnostic output, if no exact target package APK is found.
- Artifact upload is configured to retain partial target APK/aconfig/idmap diagnostics even when a later step fails.
- Latest workflow edits are in branch HEAD `a65122d61a8568e5ef18e0adb79e0a0a22794a2d`; a fresh run for these edits has not yet been observed.
- The workflow supports manual dispatch. If no push-triggered run appears, open https://github.com/Rvkss/PayloadActions/actions/workflows/camellia-ui-source-overlay-validation.yml, select branch `hyperos3-camellia-integration-carryforward`, and press **Run workflow**.
- No `idmap2 create` or `idmap2 dump` result has passed yet. The extracted SystemUI target APK is ready for the next run; Settings target is still unresolved.

### Safety and next actions
1. Verify current branch HEAD and this checkpoint.
2. Run the latest workflow manually if it did not trigger for HEAD `a65122d`.
3. Confirm SystemUI idmap2 create/dump against target APK hash above.
4. Inspect `Settings-APK-CANDIDATES.txt` and find the exact `com.android.settings` target package; never use a donor or guessed Settings APK.
5. Decode and report QS flag values as image defaults; do not infer live `/data` overrides.
6. Only after idmap success, continue with Kotlin/SystemUI compilation and later runtime testing.
7. Keep both Compose QS and project HyperOS Control Center flags OFF until tested; preserve `QSFragmentLegacy` fallback.
8. No handset install, activation, recovery operation or flash.
