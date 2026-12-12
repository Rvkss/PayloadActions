# HyperOS 3 camellia integration workbench

This branch is a separate, isolated work area for integration engineering. It was created from an earlier shared history with `hyperos3-camellia-port` and does not alter that branch. The two branches have since diverged; compare them before consolidation and never merge either wholesale without review.

## Objective
Build an Android 16 LineageOS 23.2 base for Redmi Note 10T 5G India (`camellia`, M2103K19I), then selectively integrate HyperOS 3 user-space components from the Redmi Note 14 5G India donor (`beryl`, OS3.0.303.0.WOQINXM). The donor is **not** a hardware base.

## Work already completed before this workbench
- Read-only extraction of target and donor logical partitions and APK/framework/native inventory.
- Static APK signer, DEX framework-reference, ELF dependency, permission and service dependency audits.
- Device-tree local manifest and source-sync recipe.
- India MIUI 14 V14.0.6.0.TKSINXM blob path audit; 8 connectivity firmware hashes differ from Global pins.
- 4 GB Dalvik profile patch applied successfully in the disposable Android 16 source tree during CI source-integration run 48820634112.

See the reports under `hyperos3-camellia/` on the parent branch.

## Integration order (parallel workstreams, shared safety gates)
1. **Base source:** sync the pinned LineageOS 23.2 tree and camellia device/kernel/MTK IMS projects.
2. **Device baseline:** extract proprietary blobs from the actual India handset/firmware; verify product SKU, RSC, boot properties, radio and camera configuration.
3. **Framework dependency graph:** for each candidate, map APK -> missing MIUI classes -> owning JAR -> Binder/service provider -> permission/signature -> SELinux -> native dependency.
4. **Low-risk assets:** stage fonts, wallpapers, ringtones and static resources separately; validate density, overlay IDs and licenses.
5. **App integration candidates:** Sound Recorder, File Explorer, Theme Manager, Gallery and WallpaperOS3 remain review-only until all dependencies resolve. Do not install them as-is.
6. **System UI:** Settings, SystemUI, launcher and plugin remain blocked for wholesale replacement. Port individual features only after matching framework APIs/services exist.
7. **Build and test:** apply device patches with checks, build on a qualified host, then test on a spare device before any daily-driver flash.

## Hard safety invariants
- Never import Beryl boot/vendor/vendor_boot/odm/modem/radio/firmware/dtbo/vbmeta/kernel/HAL/camera/display binaries into camellia.
- Keep India-specific firmware and proprietary blobs. Do not silently substitute Global files.
- No blind APK/JAR replacement, signature bypass, permission broadening or SELinux permissive mode.
- No flashable package is produced by this workbench.
- Do not call static analysis a runtime compatibility test.

## Host limitation
A full Android 16 build requires a qualified x86_64 Linux host. The measured GitHub Actions runner had 15 GiB RAM and 86 GiB free disk; the documented gate is 64 GiB RAM and 400 GiB free fast storage. The orchestration script intentionally stops before sync/build on an undersized host.

## How to use
On a qualified Linux build host, clone this repository branch and run:

```sh
bash tools/camellia-integration.sh preflight
bash tools/camellia-integration.sh sync
bash tools/camellia-integration.sh integrate
bash tools/camellia-integration.sh build
```

The script requires explicit local India blob extraction and never downloads or inserts proprietary firmware from the donor. See `SOURCE_SYNC_AND_BUILD.md` for the pinned source and patch details.

## Honest current status
The pinned LineageOS 23.2 partial source sync completed successfully in CI run 48820634112. The 4GB heap patch and six selected shared fixes applied cleanly in the disposable source tree; source identity and patch report artifact was uploaded. This is a partial source integration result, not a complete Android source sync/build or ROM release. No HyperOS framework merge, ROM compilation, boot test or device test has been completed.

## Verified recovery update (2026-12-12)

The following evidence was recovered directly from GitHub Actions logs and retained artifacts:

- ROM extraction run **#87** (run ID `48802748638`) completed successfully. The target archive SHA-256 was `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`; the selected Beryl donor fastboot archive MD5 was `d01576a00fce56df137f5bb6e24a164f`.
- The extraction job reported 8,621 target filesystem files and 6,518 donor filesystem files. Its retained `camellia-rom-extraction-inventory` artifact (ID `16531932158`) contains inventories and static audit JSON reports, not the extracted ROM images or a reusable source tree. The temporary extraction workspace was not retained as a full ROM artifact.
- Partial source sync/integration run **#7** (run ID `48826772033`) completed successfully. Its review artifact (ID `16544773947`) records 14 synced project revisions, the 4GB Dalvik heap profile, and six selected shared patches applied in the disposable CI tree. Four additional patches were deliberately deferred.
- Latest workbench validation run **#40** (run ID `48911795912`) completed successfully: static validation, device patch/product target checks, and pinned commit existence checks all passed. This validates source pins and patch applicability; it does not mean a full Android source tree was synced in that run.
- The extracted donor super image has eight logical partitions. Beryl is a different hardware platform; its boot/vendor/firmware/radio/camera/kernel/HAL partitions remain prohibited for camellia.
- Static gates remain closed: no donor APK/JAR/native binary has approval for automatic copy; no flashable ZIP, full ROM build, boot test, or India handset runtime test exists.

This update records recovered evidence only. It does not change the no-flash safety gate or claim a full Android build.
