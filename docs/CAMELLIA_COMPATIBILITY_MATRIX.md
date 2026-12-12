# Camellia HyperOS 3 compatibility matrix and integration gates

Status: planning matrix populated only with evidence already recorded in the port audit. No donor component is approved for integration until its exact artifact, dependency and runtime evidence is attached.

## Fixed project inputs

| Item | Selected value | Confidence / caveat |
|---|---|---|
| Target handset | Redmi Note 10T 5G India, M2103K19I, camellia | User handset; 4 GB RAM |
| Target base | Unofficial LineageOS 23.2 / Android 16 for camellia | M2103K19I is upstream-untested; M2103K19C testing is not India-SKU validation |
| SoC | MediaTek MT6833 / Dimensity 700 | Preserve target-device hardware stack |
| Donor | Redmi Note 14 5G / POCO M7 Pro 5G beryl, OS3.0.303.0.WOQINXM, Android 16 | Dimensity 7025-Ultra; framework/app donor only |
| Stock reference | MIUI 14 Android 13, V14.0.6.0.TKSINXM | India stock reference for device-specific behavior |
| Build state | No merged ROM compiled or validated on M2103K19I | Do not flash |

## Component compatibility matrix

Classification meanings:
- **Portable candidate**: may be evaluated for transfer after dependency/signature/permission checks; not automatically approved.
- **Patch-required candidate**: may be adapted only after framework/API and policy gaps are understood.
- **Device-bound — preserve**: retain camellia base implementation and hardware configuration.
- **Reject donor transplant**: donor binary/config is unsafe or incompatible to transplant.
- **Pending evidence**: no exact component-level artifact result has yet been attached to this row.

| Subsystem / inputs | Current classification | Evidence / known issue | Gate before integration |
|---|---|---|---|
| Android 16 base device tree | Device-bound — preserve | LineageOS 23.2 camellia source selected; India SKU untested upstream | Apply published patches; build target base; validate exact M2103K19I |
| Kernel and kernel modules | Device-bound — preserve | Camellia 4.14.357-openela source recorded | Build from camellia source; module ABI and boot tests |
| boot, DTB, DTBO, vendor_boot | Device-bound — preserve | BoardConfig records A/B/dynamic partitions; stock DTBO is device-specific; recovery is in boot | Compare handset partition metadata and image headers; no beryl image substitution |
| vendor, firmware, modem/RIL, connectivity | Device-bound — preserve | Different SoC/platform; vendor API and native dependency mismatches recorded | Exact India stock/base ABI, IMS and radio tests |
| HALs: camera, audio, display, touch, fingerprint, sensors | Device-bound — preserve | Hardware integration is camellia-specific | HAL/VINTF/service and real-device functional tests |
| fstab, init, VINTF, sepolicy | Device-bound — preserve | Must match camellia vendor and Android 16 base | Merge-policy review, never copy beryl device policy wholesale |
| Framework jars and framework-res | Patch-required candidate | Audit records MIUI-specific framework dependencies | Per-jar API/dependency diff, boot-classpath and resource overlay checks |
| SystemUI | Patch-required candidate | Doner/base API and resource compatibility not yet itemized | Resolve framework APIs, overlays, permissions, signature/shared UID and SystemUI boot tests |
| Settings | Patch-required candidate | Exact package-level compatibility evidence pending | Dependency/API review, privileged permissions and settings provider checks |
| Xiaomi services / framework extensions | Pending evidence | Audit records 133 vendor API references across donor comparison; not yet mapped to individual packages here | Map every referenced service/API to target implementation or explicit shim |
| Launcher and user apps | Portable candidate, per-package only | APK inventory/signature work exists; four zero-byte APKs recorded in prior audit | Reject zero-byte APKs; verify signatures, SDK, ABI, dependencies, intents and permissions |
| Native libraries / executables | Reject unless individually proven | Prior comparison records 900 missing native dependency references and 114 architecture mismatches | ELF machine/class, DT_NEEDED, linker namespace and target ABI verification |
| Resource-only overlays | Portable candidate, per-overlay only | 739 non-executable resource entries were recorded; these are not proof of portability | Resource ID collision, overlay target, RRO policy and resolution tests |
| IPsec monitor / IMS policy | Pending India-stock evidence | Focused workflow exists to capture exact stock ipsec_mon ELF/init/SELinux/dependency evidence; push run lookup returned no runs | Run workflow, inspect text artifact, compare target service/policy and test IMS |
| Jio VoLTE / 5G | Device-bound — critical acceptance gate | User requires Jio service; India SKU and IMS behavior not yet proven | SIM registration, IMS registration, VoLTE calls, 5G attach/data and fallback tests |
| Wi-Fi / Bluetooth / GPS / NFC | Device-bound — critical acceptance gate | No new component-level results in this checkpoint | Connectivity, suspend/resume, coexistence and location tests |
| Encryption / OTA / recovery | Device-bound — critical acceptance gate | A/B dynamic partition layout recorded; handset partition metadata still needs confirmation | Metadata, slot switching, sideload, data encryption and restore tests |
| Performance / memory / battery | Patch-required / pending measurement | Device has 4 GB RAM; no measured port result | Cold boot, idle RAM, app launch, thermal throttling, standby drain and sustained load |

## Existing audit findings to carry forward — do not repeat extraction

The prior read-only inspection recorded:
- Approximately 9,082 files in the camellia Android 16 base and 6,518 in the beryl donor.
- Eight logical partitions identified.
- APK/framework comparison, dependency, permissions, signer, manifest and extraction audit tooling completed.
- 26 project checks passed in the earlier Actions run.
- Comparison findings: MIUI-specific framework dependencies, 133 vendor API references, 900 missing native dependency references, 114 architecture mismatches, four zero-byte APKs and 739 non-executable resource entries.

These counts are triage signals, not per-package approval. The original inspection outputs/artifacts remain the source of truth; do not rerun full extraction just to recreate them.

## Parallel work lanes

1. **India stock/IPsec lane** — run the existing focused `camellia-ipsec-stock-review.yml`; capture exact stock binary/init/policy/library metadata; do not claim complete until the artifact is available and reviewed.
2. **Donor framework lane** — use the existing pinned beryl donor inventory; build package-by-package allow/patch/reject lists from actual APK and dependency reports.
3. **Base device lane** — reconcile camellia device tree, kernel, modules, vendor dependencies, VINTF and SELinux; retain the India SKU untested warning.
4. **Integration design lane** — define the smallest first merge set (resource-only overlays and independently compatible apps before framework/SystemUI); record exact source/destination paths and rollback.
5. **Validation lane** — prepare static checks and device test matrix for boot, telephony/IMS, Jio, connectivity, camera, audio, display, touch, fingerprint, sensors, encryption and OTA.

## Hard release gates

No experimental flash until all are true:
- Base ROM builds successfully from pinned sources.
- Every included donor file has a recorded source hash, target path, classification and dependency/permission/signature review.
- No donor boot/vendor/modem/firmware/DTBO/device configuration is included.
- Dynamic partition and image sizes are verified against the actual M2103K19I handset.
- SELinux, VINTF, init and privileged permission checks pass.
- Flash package, checksums, recovery/fastboot restore path and rollback instructions are reviewed.
- Exact India handset test plan is ready; Jio VoLTE/5G is an explicit acceptance gate.
- Bootloader is never relocked on an unofficial/test-key build.

## Next exact actions

1. Obtain and review the focused India stock IPsec artifact (workflow file is present; this checkpoint did not find a push-triggered run).
2. Locate/download the already-produced base and donor inspection artifacts; reconcile their actual package/partition data into package-level rows in this matrix.
3. Produce a first allowlist containing only independently verified portable overlays/apps; keep framework/SystemUI patch candidates out until their API/dependency gaps are resolved.
4. Start controlled integration only after the allowlist and target base build are reproducible.

Checkpoint: branch `hyperos3-camellia-next-stage` created from `main` after checking the existing branch list. This file is a new evidence-gated work plan, not a claim that a ROM build or device test has happened.
