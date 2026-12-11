# Camellia HyperOS 3 Port — Engineering Plan

## Architecture
- Base: LineageOS 23.2 / Android 16 for camellia.
- Donor: HyperOS 3 Android 16 for beryl, India region; prefer 3.0.303.0 after verified acquisition.
- Hardware foundation: camellia stock V14.0.6.0 firmware + camellia vendor blobs, kernel, modules, device tree, VINTF and sepolicy.
- Never transplant beryl boot, vendor, odm, modem, firmware, kernel, dtbo or hardware HALs.

## Integration tiers

### Tier 0 — safe visual assets
- Wallpapers, ringtones, notification sounds, fonts and boot animation after licensing/format checks.
- Icons and static resources where target framework resource IDs resolve.
- Must not replace boot-critical resources or break density/config overlays.

### Tier 1 — isolated apps
- HyperOS apps that run on Android 16 without donor-only shared libraries or privileged framework APIs.
- Install as regular apps first; promote to product/system only if privileged permissions are demonstrably required.
- Verify package signatures, shared UID assumptions, target SDK, ABI, native libraries, exported components, provider authorities, permissions and background services.
- Do not bundle duplicate Google/AOSP core apps or conflicting package names.

### Tier 2 — overlays and configuration
- RRO overlays for Settings, SystemUI, framework and product resources only after comparing target resource IDs/config qualifiers.
- Keep camellia-specific display, notch/cutout, brightness, camera, telephony, power and hardware configs.
- Test overlay priority, idmap generation, resource lookup and boot.

### Tier 3 — framework / system UI services (high risk)
- Control Center, SystemUI plugins, Settings extensions, framework jars, system_server services and Xiaomi-specific service stack.
- Require dependency graph, matching Android API level, compatible binder interfaces, native libraries, permissions, SELinux policy, init rc, VINTF and service registration.
- Port one subsystem at a time; retain a bootable fallback. Never replace all framework jars as a batch.

### Tier 4 — device/hardware stack (prohibited from donor)
- Kernel, vendor, odm, firmware, modem, radio, camera HAL, audio HAL, sensors, fingerprint, display, power and thermal HAL remain camellia-native.
- Only accept a device-side patch when source proves it is for MT6833/camellia and the change is independently tested.

## Component audit schema
Every proposed donor component gets a machine-readable record:
- donor_path, package_name, version, partition, file_hash
- min_sdk, target_sdk, ABI, native_libs, shared_libraries
- required_permissions, privileged_permissions, signature_or_shared_uid
- framework_classes, binder_services, content_providers, intent_actions
- init_rc, properties, VINTF, SELinux domains/types, overlay_targets
- target_api_compatibility, device_dependencies, risk_level
- integration_method, test_cases, test_result, rollback_action

## Validation gates
1. Source archive integrity: SHA-256/MD5 and archive test.
2. Partition inventory: names, filesystem, image size, sparse/raw status, dynamic group and slot metadata.
3. Target baseline: inspect existing Lineage ZIP updater, payload metadata, boot image, vbmeta and fstab.
4. Donor extraction: inspect only; never execute Xiaomi flash scripts.
5. Static compatibility: APK manifest/aapt dump, package/native library inventory, jar/class references, overlay resource diff, permission allowlists, VINTF and SELinux checks.
6. Repack: filesystem consistency, ownership, modes, file_contexts, symlinks, fs_config, dexpreopt handling, signing and ZIP verification.
7. Boot image: preserve kernel, dtb/dtbo and recovery ramdisk appropriate to camellia.
8. Flash package: assert exact device codename/model, slot strategy, partition size bounds, firmware prerequisite and rollback.
9. Real-device matrix: record PASS/FAIL/NOT TESTED for every function listed in RESEARCH_LOG.md.
10. Release: no release candidate until boot, telephony/5G/VoLTE, camera, Wi-Fi, Bluetooth, fingerprint, sensors, charging/thermal and recovery are all tested on M2103K19I.

## Known install/recovery constraints
- Upstream camellia guide says there is no dedicated recovery partition; recovery is inside boot.img.
- Upstream explicitly says TWRP/OrangeFox cannot install this package and replacing boot with them replaces the kernel. Use the ROM's matching boot/recovery design only.
- The guide says volume keys navigate and power selects; touch recovery is not expected.
- It requires MIUI 14 Android 13 V14.0.x firmware; blobs are from V14.0.6.0. Verify exact regional firmware and tee/scp dependencies.
- Never relock bootloader with test-key boot/vbmeta.
- fastboot -w is documented as not formatting userdata correctly; do not use it as a substitute for the specified recovery format procedure.

## Build resource policy
- First produce static analysis and image repack workflows on the available runner.
- Measure peak disk/RAM before full source sync. 90 GB/15 GB RAM is not assumed sufficient for a full AOSP clean build.
- Persist only source archives, checksums, manifests, audit reports, final build scripts and tested artifacts; delete extracted temporary copies only after upload verification.
