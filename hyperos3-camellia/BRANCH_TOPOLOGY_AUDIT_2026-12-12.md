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


## Updated topology — integrated build line

- `hyperos3-camellia-port`: `ea1ec5c939c0f2f5e3bbf6b39342b050b52a6eed`, analysis/audit base.
- `hyperos3-camellia-integrated`: `d1a0d2e455049308839d70d940b47151458dfc56` at checkpoint creation; direct descendant of the port head, **49 ahead / 0 behind**, merge base exactly `ea1ec5c939c0f2f5e3bbf6b39342b050b52a6eed`. This is the active source-integration line.
- `hyperos3-camellia-build-integration`: staging branch from an earlier port head; preserve as history, do not merge wholesale.
- `hyperos3-camellia-integration-carryforward`: alternate staging branch; its successful India extraction-selector preflight was reused, but the branch is not canonical.
- `hyperos3-camellia-integration-workbench`: still separate/divergent; preserve as evidence, do not merge wholesale.

No branch was force-updated, rebased, merged or deleted. The clean integrated branch carries the current port audits plus reviewed source-sync tooling, India product identity candidate, manual-only India proprietary list and hard blob-hash build gate. See `CHECKPOINT_2026-12-12_INTEGRATED_BRANCH.md` for current run IDs and blockers.
