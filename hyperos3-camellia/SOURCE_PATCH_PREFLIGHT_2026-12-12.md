# Android 16 Lineage patch applicability preflight

Date: 2026-12-12  
Workflow: [Camellia Android 16 source patch preflight #1](https://github.com/Rvkss/PayloadActions/actions/runs/48924416155)

## Result

<status>PASS</status> All 10 device-tree shared patches apply cleanly with `git apply --check` to shallow clones of the current `lineage-23.2` branch.

| Target project | Patches | Result |
|---|---:|---|
| `packages/modules/Wifi` | 3 | PASS |
| `packages/modules/Bluetooth` | 3 | PASS |
| `hardware/lineage/interfaces` | 1 | PASS |
| `hardware/interfaces` | 1 | PASS |
| `frameworks/av` | 1 | PASS |
| `packages/apps/FMRadio` | 1 | PASS |
| **Total** | **10** | **10 PASS / 0 conflict** |

The workflow also fetched the exact pinned camellia device-tree commit `b66891910372565684035903164a1aadb916cd69` and verified checkout at that SHA.

## Limitations

- This validates patch applicability only against the current branch tips of the six LineageOS projects. It is not a full `repo sync`, and the external project branch tips are not pinned by this check.
- No source compilation, patch runtime test or Android 16 build was performed.
- The full source tree still needs a suitable x86_64 Linux host with roughly 64 GB RAM and 400 GB free fast storage. Current GitHub runner capacity is insufficient for the complete Android build.
- Do not force-apply patches if the upstream branches move; rerun this preflight against the exact synchronized revisions before building.
