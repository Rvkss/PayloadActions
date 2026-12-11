# RUN 87 — HyperOS 3 / camellia extraction and compatibility triage

Date: 2026-12-11  
Repository branch: `hyperos3-camellia-port`  
Workflow run: [48802748638](https://github.com/Rvkss/PayloadActions/actions/runs/48802748638)  
Commit: `677de8890f0e62a4a55bb86551a30977851c5f80`

## Verified source inputs

- Target: LineageOS 23.2 Android 16 for camellia, archive SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`.
- Donor: Redmi Note 14 5G India (beryl), HyperOS 3 Android 16 `OS3.0.303.0.WOQINXM`, fastboot archive MD5 `d01576a00fce56df137f5bb6e24a164f`.
- Both archives downloaded, checksummed and unpacked successfully in the workflow.
- Donor `super.img` was parsed into eight logical partitions: `product_a`, `system_a`, `system_ext_a`, `vendor_a`, `mi_ext_a`, `odm_dlkm_a`, `system_dlkm_a`, `vendor_dlkm_a`.

## Read-only extraction results

- Target filesystem inventory: 9,082 files.
- Donor filesystem inventory: 6,518 files.
- Static package comparison: 159 target packages and 287 donor packages; no APK metadata parse errors in that comparison.
- Signer audit verified 159 target APKs and 354 donor APK variants. Across 43 matched package variants, zero certificate matches were found; these are not safe to replace blindly.
- APK review ranking: 5 first-wave static-review candidates, 62 blocked/device-critical candidates, 180 later-review candidates and 64 optional Google-app candidates.
- First-wave *review only* candidates: MIUI Sound Recorder, Theme Manager, File Explorer, Gallery and Wallpaper.
- DEX audit found 133 donor APKs with MIUI/vendor framework type references; donor framework contains 7,215 vendor-class definitions not present in the target framework scan.
- ELF audit found 900 donor libraries with dependencies not found in the target library inventory and 114 machine/ABI mismatches. This includes architecture-specific APK payloads; each candidate needs per-APK ABI filtering and runtime validation.
- Permission audit recorded 5,782 requests whose definitions were not found in the target permission XML inventory. This is a static warning, not proof that all are required or denied.

## Safety decision

**No donor binary has been copied into the target and no flashable ZIP is authorized by these results.** The generated policy explicitly sets both `automatic_merge_allowed=false` and `flashable_zip_allowed=false`.

The beryl hardware stack must remain excluded: boot/kernel, vendor, odm, modem/radio firmware, dtbo, vbmeta and other device-specific firmware/partitions. Continue to preserve camellia's own device tree, kernel and India firmware baseline. Camera, telephony, 5G and Jio VoLTE are device-critical and remain blocked until their camellia-specific dependencies and runtime behavior are proven.

## Next engineering work

1. Split the review queue by feature and ABI, beginning with the five low-risk review candidates.
2. For each candidate, inspect signer lineage, shared UID, manifest permissions, DEX framework references, native libraries and overlay/resource dependencies.
3. Determine whether a candidate can run against AOSP/Lineage Android 16 without importing beryl hardware services. Reject packages that require missing Xiaomi framework classes or proprietary services that cannot be safely supplied.
4. Build only reversible, isolated test modules for candidates that pass static review; do not create a full ROM ZIP until integration and device tests pass.
5. Validate boot, display, audio, Wi-Fi, mobile data, 5G, VoLTE, camera, fingerprint, sensors, charging, suspend/resume and SELinux on camellia before any release.

## Scope limitation

This run proves successful source download, partition extraction and static inventory/audits. It does **not** prove bootability, feature compatibility, successful source merge, ROM compilation, or on-device operation.