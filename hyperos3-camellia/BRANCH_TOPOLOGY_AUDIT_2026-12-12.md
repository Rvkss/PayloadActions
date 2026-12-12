# Git branch topology audit — HyperOS 3 camellia — 2026-12-12

This is a read-only comparison of current branch heads. It prevents accidentally treating stale or divergent branches as fast-forward continuations.

## Current branch heads inspected

| Branch | Head | Role / decision |
|---|---|---|
| `hyperos3-camellia-port` | `be27135f37322997f53cf7e6ea876a47fed70515` | Active ROM analysis/integration branch; current source of the newest static audits and checkpoints. |
| `hyperos3-camellia-integration-workbench` | `95ac3d190f77616c34684b199846da058ba63083` | Separate workbench with partial-source-sync and validation workflows; now explicitly marked divergent. Preserve as evidence; do not merge wholesale. |
| `hyperos3-camellia-next-stage` | `7174990f41f61fb84a5b7f32921b607657fd2785` | Stale branch with older status / donor / IPsec workflow commits; not the current integration head. |
| `main` | `d37be7bdbc37d64b429e0ecb361ec4af97965c14` | Default branch for the original PayloadActions extractor and project health workflow; not the ROM integration base. |
| `launcher-v2.2-test` | `6b837de8877784477058c139763ebe3fe9524436` | Legacy standalone launcher work; not the HyperOS ROM integration base. |
| `edit-rom-prep.yml` | `96ea0cf23f28cd59d5f81129d81f7f2d1ada4cfe` | Legacy ROM-prep/extractor branch; not the current HyperOS integration base. |

## Exact GitHub compare results

Compared against current port head `be27135f37322997f53cf7e6ea876a47fed70515`:

- Workbench: **diverged**, common merge base `26cb44469c73bcd306353947f3f1e9c88a82b82e`; 77 commits unique to workbench and 118 unique to port.
- Next-stage: **diverged**, common merge base `bc8617cb8b1e63feebb6edfb50c02329d24eb120`; 20 commits unique to next-stage and 369 unique to port.
- Main: **diverged**, same merge base `bc8617cb8b1e63feebb6edfb50c02329d24eb120`; 19 commits unique to main and 369 unique to port.
- Launcher-v2.2-test: **diverged**, same merge base `bc8617cb8b1e63feebb6edfb50c02329d24eb120`; 40 commits unique to launcher branch and 369 unique to port.
- edit-rom-prep.yml: port is 385 commits ahead; this branch has no unique commits beyond its own head.

## Critical integration consequence

The workbench has valuable work not present on the port branch:
- `.github/workflows/camellia-partial-source-sync.yml`
- `.github/workflows/camellia-shared-patch-audit.yml`
- `.github/workflows/camellia-workbench-validate.yml`
- `tools/camellia-integration.sh`
- a separately revised pinned local manifest and workbench/checkpoint documentation.

The port branch has 118 unique commits of newer ROM analysis, including India IMS/IPsec, kernel/DTB, product identity, APK signer/permission, native provider and UI integration reviews. The port branch does not contain the workbench's partial-source-sync workflow or host orchestration script.

Do **not** merge either branch wholesale. The next consolidation should create a fresh branch from the current port head, review the workbench-only workflow/script/manifest diffs one by one, and selectively carry over only the required source-sync and integration tooling. Revalidate all pinned revisions and safety gates after copying. Keep both original branches intact.

## Verified related workbench CI

- Partial Android 16 source sync: run `48936891572`, SUCCESS, artifact `16600457231`.
- Workbench validation: run `48936891577`, SUCCESS; a later validation after checkpoint commit `b1421953` also succeeded as run `48937563898`.
- Shared patch compatibility: run `48936891548`, SUCCESS.
- The partial-sync artifact records six shared patches applied and the 4GB Dalvik profile applied only in the disposable CI source tree. This is not a full source sync or ROM build.
- Workbench branch validation after subsequent checkpoint/documentation updates was running/queued at last poll; recheck current run status before reporting it complete.

## Safety and status

No branch was force-updated, merged, rebased or deleted in this audit. No source binary, kernel, vendor, modem, firmware or partition was modified. No ROM build, flashable ZIP, flash or device runtime test was performed.


## Continuation branch reconciliation — 2026-12-12

The current engineering continuation is `hyperos3-camellia-integration-carryforward` (head at audit time: `c09fddf92fcdafa73c9bf969cf77da4a005ee8ae`). It is intentionally not merged into any historical branch.

Exact GitHub compare results with the carry-forward branch as the comparison head:

| Compared branch | Compare status | Carry-forward ahead | Carry-forward behind | Decision |
|---|---:|---:|---:|---|
| `hyperos3-camellia-port` | diverged | 68 | 2 | Retain both; carry-forward includes selective workbench tooling |
| `hyperos3-camellia-integrated` | diverged | 68 | 51 | Keep separate; product patch has now been selectively carried forward |
| `hyperos3-camellia-integration-workbench` | diverged | 189 | 77 | Preserve as evidence; no wholesale merge |
| `hyperos3-camellia-next-stage` | diverged | 440 | 20 | Historical analysis branch; no wholesale merge |
| `hyperos3-camellia-build-integration` | diverged | 71 | 21 | Inspect candidate deltas individually; do not merge blindly |
| `main` | diverged | 440 | 19 | Original extractor branch; not the ROM integration base |

Additional active/legacy refs still present: `edit-rom-prep.yml`, `launcher-v2.2-test`. They are not ROM integration bases.

## Carry-forward integration state

- India identity evidence document confirms M2103K19I, HWC India, SKU camellia, RSC camelliain, and distinct Android 13 product / Android 12 vendor fingerprints. This supports a dedicated India product variant without collapsing partition fingerprints.
- Candidate patch `0002-camellia-india-product-identity.patch` is now in carry-forward. It declares the India product and userdebug lunch target, removes inherited Global TKSMIXM product fingerprint/BuildDesc overrides, retains the stock India mod-device identity, and preserves the exact captured vendor fingerprint. Static syntax checks pass; disposable full source application is pending run 48940394569.
- Integration script applies patch 0002 idempotently only after checking the captured identity evidence. The build path now refuses the Global lunch target and requires the India product model, mod-device and vendor fingerprint assertions.
- No build, image, flashable ZIP, or handset flash is implied by these source and CI checks.


## Updated branch heads and comparison — 2026-12-12 (Run 95)
- Carry-forward head used for this audit: `5d9db4206861b90cd8b7d2f5979447460e9bda1d`.
- Compared with carry-forward: port diverged (78 ahead / 2 behind); integrated diverged (78 / 61); workbench diverged (199 / 77); next-stage diverged (450 / 20); build-integration diverged (81 / 21); main diverged (450 / 19).
- Keep carry-forward as the active continuation. Do not merge any divergent branch wholesale. The India product patch was selectively copied and then corrected to avoid an unverified vendor fingerprint override.
