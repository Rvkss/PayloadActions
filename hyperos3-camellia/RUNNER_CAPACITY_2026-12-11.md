# Measured GitHub Actions runner capacity

Workflow: https://github.com/Rvkss/PayloadActions/actions/runs/48777712621
Date: 2026-12-11
Runner image: Ubuntu 26.04.1 LTS
CPU: 4 vCPU
RAM: 15 GiB
Disk: 145 GiB total, 87 GiB free at preflight (86 GiB available in RUNNER_TEMP)

## Decision

- Full clean Android 16 AOSP/LineageOS source sync + compile is blocked on this runner: the measured 15 GiB RAM and 86 GiB free disk are below this project's conservative 32 GiB RAM / 120 GiB free-disk preflight threshold.
- The runner is suitable for the currently running ROM archive downloads, partition extraction, static APK/framework/overlay analysis, device firmware inventory, script tests, image-level repack experiments and small incremental operations.
- Do not start a full repo sync/build on this runner; it risks filling the workspace and losing the extracted analysis.
- Reassess only if the actual runner class changes and a new preflight measures at least the stated minimums.

This does not block continued ROM engineering: use the existing runner for extraction, India firmware/blob comparison, compatibility triage and packaging-tool development. It does block claiming a full source-based ROM compilation has been completed.


## Current Android 16 / LineageOS source-build requirement check (2026-12-11)

The official current AOSP setup guide specifies a 64-bit x86 Linux host, at least 400 GB free disk (about 250 GB checkout plus 150 GB build output) and a minimum of 64 GB RAM. The LineageOS build wiki likewise calls for 64 GB RAM and 400 GB storage for LineageOS 21 and newer. References:
- https://source.android.com/docs/setup/start
- https://lineageos.github.io/lineage_wiki/emulator.html

The measured Actions runner (15 GiB RAM, 86 GiB free at preflight) is far below those current full-build requirements. The earlier 32 GiB RAM / 120 GiB free threshold is suitable only as a rough lower-bound preflight for small experiments; it is not a safe full Android 16 source-build specification.

**Full source compile remains blocked until a suitable host is available.** For this project, provision or borrow a 64-bit x86_64 Linux host with at least 64 GB RAM and 400 GB free fast storage. Do not start a full `repo sync` or clean LineageOS build on the present runner. Continue using Actions for archive extraction, static audits, script tests and small image-level tooling only. No paid server has been provisioned.
