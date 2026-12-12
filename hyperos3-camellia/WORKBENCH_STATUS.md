# Workbench status

Updated: 2026-12-11

- Isolated work branch: `hyperos3-camellia-integration-workbench`, based on `hyperos3-camellia-port`.
- Workbench design, component integration gates, first-wave deeper static audit, guarded source orchestration and parallel CI validation are committed.
- CI run 11 passed all nine jobs: shell/XML/safety checks, 4GB patch applicability against the exact pinned device-tree revision, lunch target verification, AOSP 4GB profile existence, and all seven pinned source revisions. https://github.com/Rvkss/PayloadActions/actions/runs/48819288430
- The 4GB Dalvik patch was verified to apply cleanly to the pinned camellia device-tree revision. The AOSP 4096 profile is specifically documented for 4GB phones; the current 6144 profile is documented for 6GB phones. Runtime memory/zygote testing remains pending.
- All seven local-manifest commit pins have been checked against their public Git repositories.
- Five first-wave HyperOS apps now have deeper static dependency, native-library and permission review. None is approved for direct install/copy.
- All ten upstream camellia shared-project patches passed sequential apply-check/application in six disposable LineageOS 23.2 project worktrees. Six low-risk/device-justified patches were selected for the disposable source integration pass; four risky or mis-layered patches remain deferred. https://github.com/Rvkss/PayloadActions/actions/runs/48820099339
- The reusable integration script now applies the 4GB heap change plus the six selected shared fixes idempotently, after context checks. The disposable partial-sync workflow is currently syncing device and shared projects and applying the same six patches.
- India SKU deep review confirmed that upstream libinit already maps HWC=India + SKU=camellia to M2103K19I and has a camelliain RSC. The Global TKSMIXM build fingerprint remains unresolved and must not be guessed.
- The exact pinned device-tree and AOSP 4GB profile checks have both passed in CI run 11.
- Important source-review finding: synced device-tree defaults still identify Global M2103K19C and Global V14.0.6.0.TKSMIXM fingerprint. India libinit maps HWC=India + SKU=camellia to M2103K19I and has camelliain RSC, but the correct India product/build identity must be derived from the actual handset before changing defaults. Do not copy the Global fingerprint or invent an India fingerprint.
- No proprietary India blob extraction, actual framework/app merge, ROM compilation, boot test or hardware test has been completed. The successful sync is a partial source integration pass, not a complete ROM source tree.
- The current Actions runner and this execution environment are undersized for a full Android build. Full build still needs a qualified x86_64 Linux host with at least 64 GiB RAM and about 400 GiB free fast storage.
- GitHub integration exposes repository read/write, branch and file operations but no repository-creation operation. This is an isolated branch inside `Rvkss/PayloadActions`, not a separate standalone repository.
- A read-only ADB helper now captures India model/SKU, stock build, vendor fingerprint, hardware/RSC and boot-state properties without collecting serial numbers or changing partitions: `tools/capture-camellia-india-identity.sh`.
- Successful partial source integration run and artifact: https://github.com/Rvkss/PayloadActions/actions/runs/48820634112.
- The orchestration script intentionally stops rather than attempting a full source sync/build on an undersized host. It also requires proprietary blobs from the exact India M2103K19I stock firmware/device.


## 2026-12-12 integrated component gate
- Added `COMPONENT_SIGNER_PERMISSION_GATE_2026-12-12.md`, combining the latest extraction artifact's DEX, signer, permission and ELF evidence for Sound Recorder, Theme Manager, File Explorer, Gallery, WallpaperOS3, Settings, SystemUI, HyperOS Launcher and Security Center.
- The report keeps every donor component review-only or blocked; no APK/JAR/native library/permission/init/overlay copy is authorized.
- Target Settings and SystemUI donor counterparts have signer mismatches; 43 matched package variants in the full signer audit have zero certificate matches. The donor-only candidate apps verify against their own certificates but have no target package counterpart, so this is not platform-signature compatibility.
- Full source compilation, flashable ZIP and device tests remain not completed. Do not flash.
