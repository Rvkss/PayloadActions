# Workbench status

Updated: 2026-12-11

- Isolated work branch: `hyperos3-camellia-integration-workbench`, based on `hyperos3-camellia-port`.
- Workbench design, component integration gates, first-wave deeper static audit, guarded source orchestration and parallel CI validation are committed.
- CI run 10 passed all nine jobs: shell/XML/safety checks, 4GB patch applicability against the device tree, lunch target verification, and all seven pinned source revisions. https://github.com/Rvkss/PayloadActions/actions/runs/48819183649
- The 4GB Dalvik patch was verified to apply cleanly to the pinned camellia device-tree revision. The AOSP 4096 profile is specifically documented for 4GB phones; the current 6144 profile is documented for 6GB phones. Runtime memory/zygote testing remains pending.
- All seven local-manifest commit pins have been checked against their public Git repositories.
- Five first-wave HyperOS apps now have deeper static dependency, native-library and permission review. None is approved for direct install/copy.
- The workflow has been extended to test the exact pinned device-tree revision and confirm the AOSP 4GB profile exists; that newer run is in progress.
- No full source sync, proprietary India blob extraction, actual framework/app merge, ROM compilation, boot test or hardware test has been completed.
- The current Actions runner and this execution environment are undersized for a full Android build. Full build still needs a qualified x86_64 Linux host with at least 64 GiB RAM and about 400 GiB free fast storage.
- GitHub integration exposes repository read/write, branch and file operations but no repository-creation operation. This is an isolated branch inside `Rvkss/PayloadActions`, not a separate standalone repository.
- The orchestration script intentionally stops rather than attempting source sync/build on an undersized host. It also requires proprietary blobs from the exact India M2103K19I stock firmware/device.
