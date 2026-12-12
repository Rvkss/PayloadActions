# HyperOS 3 camellia — modular batch checkpoint (2026-12-12)

## Current repository state
- Repository: `Rvkss/PayloadActions`
- Active branch: `hyperos3-camellia-integration-carryforward`
- Verified code HEAD before this checkpoint file: `5817c9eceba99eb5a3d7c84e84337e54abbf1295`
- Previous batch code commit: `e9d3692843ffa5bbc56db0ea97552a5b38e833a2`
- SDK workflow correction commit: `10eb75ac2b9b32ebd53f54905b85bbe56b48a908`
- Latest workflow fix commit: `5817c9eceba99eb5a3d7c84e84337e54abbf1295`

## Completed in this batch
1. Fixed `.github/workflows/camellia-integration-static-validation.yml`: the manifest contains 8 `<extend-project>` entries, not 7.
2. Updated existing launcher source rather than creating a new launcher from scratch:
   - blue HyperOS-inspired clock card and lighter home styling;
   - rounded icon frames;
   - 5-column default grid, configurable 4/5/6;
   - icon size default 52dp;
   - Personalisation settings text and options;
   - launcher version `2.3-hyperos-style`, versionCode 23.
3. Added `.github/workflows/camellia-modular-hyperos-build.yml` with independent parallel jobs:
   - static validation;
   - launcher debug APK build;
   - RRO readiness artifact.
4. Added `overlays/hyperos3-rro/README.md` and `MODULAR_UI_BUILD_STATUS_2026-12-12.md` with fail-closed RRO status.

## Verified CI
- Old failed static run: `48947082113`; exact cause was assertion `len(extend-project)==7`, while the manifest has 8.
- Corrected static validation run: `48961752351` — SUCCESS.
- First modular run: `48961752424` — failed because the setup-android action attempted to install obsolete SDK package `tools`.
- Second modular run: `48961857647` — failed because `yes | sdkmanager --licenses` hit a broken pipe under pipefail.
- Corrected modular run: `48961924798` — SUCCESS. All 3 jobs passed:
  - `static-validation`: SUCCESS
  - `launcher-build`: SUCCESS
  - `rro-readiness`: SUCCESS (readiness report only; not an RRO APK)

## Launcher build artifact
- Artifact ID: `16611092807`
- Artifact name: `camellia-hyperos-style-launcher-debug`
- Artifact digest: `sha256:d72f1a25ac5c6c0aa13a705f7327c0208521ae90f23b43ec252d072cb66626dc`
- APK SHA-256: `c0bde15472c7aefb81a1e94b18d4940e9cb664f1d87fed858b42973bb9add39c`
- APK size: 5,907,030 bytes.
- APK is debug-signed, not platform-signed. Build success does not equal device runtime validation.

## RRO findings / limitations
- Source review artifact: run `48936973895`, artifact `16601172836`, SHA-256 `37d04acc08305ee288e3941edbe9c7c538cf9d05c0f2c34d4fcfff5561261d9b`.
- Reviewed Android 16 source revisions:
  - frameworks/base: `9267ac4a5fd7a2480466c486f956b5c1698b147d`
  - packages/apps/Settings: `252409ee930c9f002fe63f7abc339cb61897e63a`
- Review found candidate resources and existing camellia RRO templates, but no explicit overlayable blocks in the reviewed SystemUI/Settings target resource trees.
- RRO readiness artifact: `16611418450`, digest `sha256:9b3f465d6a3b29a2f507b2951df29a71a2bd84c99a58b69bc7b2a7ce01661c0f`.
- Therefore no speculative Framework/SystemUI/Settings overlay APKs were created. Do not bypass overlayable policy. RRO cannot create a new Control Center layout or behavior; that needs SystemUI implementation.

## Still NOT done / not claimed
- No SystemUI Control Center implementation.
- No Framework/SystemUI/Settings RRO APK build, idmap2 validation, activation or device test.
- No full Android 16 ROM build or flashable ROM ZIP.
- No handset installation or flash.
- No Jio 5G/VoLTE, IMS/RIL, camera, audio, Wi-Fi, Bluetooth, sensors or modem runtime gates cleared.
- Keep all beryl hardware/kernel/vendor/modem/firmware partitions excluded.

## Next actions (do not repeat completed work)
1. Re-verify branch HEAD and this checkpoint.
2. Do not rebuild the launcher unless its source changes; use artifact `16611092807`.
3. Inspect the exact LineageOS 23.2 target overlayability/resource policy and compiled resource tables before adding any RRO resources. If no supported overlay points exist, keep the RRO blocked and implement UI behavior separately.
4. Design a separate, reversible SystemUI Control Center implementation only after identifying a supported integration path; do not replace stock SystemUI blindly.
5. Later perform device-side install and functional tests only with explicit user approval; never flash the ROM before all release gates pass.

## Copy/paste continuation command
```text
HYPEROS 3 CAMELLIA — CONTINUE FROM MODULAR BATCH CHECKPOINT

Repository: Rvkss/PayloadActions
Active branch: hyperos3-camellia-integration-carryforward
Latest verified code HEAD before checkpoint: 5817c9eceba99eb5a3d7c84e84337e54abbf1295
Checkpoint: hyperos3-camellia/CHECKPOINT_2026-12-12_MODULAR_BATCH.md

First verify the branch HEAD, this checkpoint, and workflow run 48961924798.
Do not repeat the completed launcher styling or CI manifest fix.
Launcher v2.3-hyperos-style debug APK already built successfully:
artifact 16611092807; APK SHA-256 c0bde15472c7aefb81a1e94b18d4940e9cb664f1d87fed858b42973bb9add39c.
Static validation run 48961752351 passed.
RRO readiness report is successful but RRO APK build remains BLOCKED because reviewed SystemUI/Settings targets had no explicit overlayable blocks/policy proof.
Next work: investigate exact Android 16 overlayability and compiled resource tables; then implement only supported RROs. Separately plan a safe SystemUI Control Center implementation. Do not copy donor SystemUI/Settings/MiuiHome/framework JARs or hardware partitions. Do not flash the phone.
At every pause, update this checkpoint with verified HEAD, commits, workflow runs, artifacts, hashes, completed work, blockers and next actions, then provide a fresh copy/paste continuation command. Never claim background work between turns.
```
