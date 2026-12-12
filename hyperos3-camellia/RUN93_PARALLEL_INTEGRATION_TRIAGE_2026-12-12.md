# Run 93 parallel integration triage — 2026-12-12

Source: GitHub Actions workflow run 93, artifact `camellia-rom-extraction-inventory` (artifact ID 16593696211; SHA-256 `6c33e2dc07db9e9da0e76aba8d9693d737efeaab9b13abd4860fb880d0f33e78`).

This is a read-only static audit of the extracted LineageOS 23.2 camellia Android 16 target and HyperOS 3 beryl donor. It does not approve binaries for installation.

## Parallel workstream results

| Workstream | Run 93 result | Decision |
|---|---:|---|
| APK metadata and package comparison | Target scan 159 APKs; donor scan 354 APKs | Inventory complete for scanned partitions |
| APK permission / privapp audit | 8,306 permission records | Static triage only; target permission gaps remain |
| APK signer comparison | 43 matched package variants; 0 certificate matches | No donor APK replacement approved |
| MIUI framework API dependency scan | 133 donor APKs reference Xiaomi/MIUI types | Framework/service work required |
| Overlay manifest audit | 47 target overlays; 88 donor overlays; all 135 review entries bundled | Manifest-only review; resource/overlayable compatibility unproven |
| ELF/native dependency scan | 2,800 donor shared-object records including 892 APK-embedded records | No donor native-library copying approved |
| Resource-only review pack | Generated successfully | Visual/resource inspection only; not an installable overlay |

## First-wave app candidate triage

All five candidates remain **BLOCKED_FOR_INSTALLATION**. The counts below are static findings from the run 93 APK, permission and DEX reports; an undefined target permission does not by itself prove runtime failure, but requires a target-side definition/permission-policy review.

| Candidate | Missing target framework classes | Donor permission requests with no target definition | Immediate blocker |
|---|---:|---:|---|
| Sound Recorder | 9 | 44 / 61 | MIUI framework classes; Xiaomi account/backup/audio integration references |
| Theme Manager | 23 | 53 / 72 | Theme/resource APIs and privileged settings permissions need full policy review |
| File Explorer | 20 | 60 / 76 | MIUI framework/miuix classes and Xiaomi mirror/theme/account APIs |
| Gallery | 37 | 75 / 85 | MiShare binder/API references and two unresolved native dependency names |
| WallpaperOS3 | 19 | 40 / 53 | MIUI motion/theme/backup API references |

The first-wave apps are donor-only variants in this target/donor comparison, so the 43 matched-package signer results do not certify their signatures. Before any isolated installation test, each candidate needs its own signer verification, exact component/service map, permission ownership and allowlist review, SELinux/domain analysis, and runtime rollback plan.

## Cross-cutting blockers

1. **Signatures:** 43 matched package variants were verifiable, but none had matching target/donor certificate digests. This blocks replacement of those matched system packages without a deliberate signing strategy. Donor-only first-wave candidates need separate signer validation.
2. **Framework/API:** Candidate apps depend on Xiaomi-specific classes not present in the target framework JAR inventory. Copying donor framework JARs wholesale is unsafe because their services, Binder interfaces, permissions, init registration and SELinux policy are coupled.
3. **Native code:** 900 donor ELF records have at least one dependency name unresolved against target partitions or the same APK/ABI; 114 records have ELF machine mismatches. These are inventory-level flags, not proof every item is unusable, but they prohibit blind copying.
4. **Overlays:** 88 donor overlays are inventoried against 47 target overlays. The bundle contains manifests for static review; resource IDs, overlayable policy, target resource parity, partition placement, signer and runtime precedence still need validation.
5. **Hardware boundary:** Keep beryl boot/vendor/odm/vendor_boot/dtbo/modem/firmware/kernel/radio/camera/MediaTek HAL and other hardware-specific binaries excluded. Preserve camellia's hardware stack.
6. **Telephony:** Jio IMS/VoLTE/5G is not proven by static extraction. India SKU runtime properties, exact India stock vendor configuration, IMS dependencies (including `ipsec_mon`), VINTF and on-device call/data tests remain outstanding.

## Work completed in this batch

- Re-checked the complete successful run 93 job: download, archive extraction, target/donor logical partition extraction, APK metadata, source inventory, resource review pack, overlay review bundle and artifact upload all completed.
- Consolidated the permission, signer, MIUI API, native ELF and overlay evidence into this triage.
- Kept automatic donor copying disabled. No APK/JAR/native library/overlay was installed or copied into a ROM image.
- No flashable ZIP was produced and no handset partition was changed.

## Next engineering gates

1. Expand candidate-specific service/component and signer analysis; prioritize isolated candidates only after their framework and permission blockers are resolved.
2. Finish overlay resource/overlayable matching and produce an explicit per-overlay allow/reject list.
3. Trace Gallery's two unresolved native names to exact providers; do not source hardware libraries from beryl.
4. Complete India stock IMS/RSC/VINTF and SKU provenance checks.
5. Apply and test the 4 GB Dalvik profile in a fully synced source tree; this is separate from kernel defconfig selection.
6. Obtain a build host with at least 64 GiB RAM and 400 GiB fast free storage before a full Android source sync/build.
7. Do not create or flash a release until reproducible build, AVB/partition sizing, sepolicy, privapp, boot and exact M2103K19I/Jio validation gates pass.

**Status:** extraction/inventory batch complete; integration remains blocked by compatibility evidence and build-host capacity. A green audit workflow is not proof of a bootable ROM.
