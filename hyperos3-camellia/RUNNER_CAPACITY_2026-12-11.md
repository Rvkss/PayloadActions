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
