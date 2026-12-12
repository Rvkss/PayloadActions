# HyperOS 3 / camellia component compatibility matrix

Status: planning matrix based on the recorded read-only inspection. This is not proof that any donor component has been integrated, built, or boot-tested.

## Fixed platform boundary

- Target: Redmi Note 10T 5G India, M2103K19I / camellia, MT6833 (Dimensity 700), 4 GB RAM.
- Android base: LineageOS 23.2 / Android 16 camellia device, kernel and vendor stack.
- Donor: Redmi Note 14 5G / beryl India HyperOS 3.1, OS3.0.303.0.WOQINXM, Android 16.
- beryl uses Dimensity 7025-Ultra. Android-version equality does not make vendor, kernel, modem, firmware, DTBO or hardware configuration compatible.
- Existing audit records ~9,082 base files, ~6,518 donor files and eight logical partitions. Prior comparison reported 133 vendor API references, 900 missing native dependency references, 114 architecture mismatches and four zero-byte APKs. Treat these as screening findings to resolve against the original reports, not as proof every listed object is unusable.

## Compatibility classes

| Subsystem / donor material | Initial disposition | Required evidence before integration |
|---|---|---|
| Boot, kernel, DTB/DTBO, vendor_boot | REJECT donor; retain camellia base | Exact India SKU partition metadata, kernel config, boot header, AVB and recovery-layout checks |
| vendor, odm, modem, firmware, radio/RIL, IMS HALs | REJECT donor; retain camellia stack | India stock vendor comparison, VINTF, ELF ABI/DT_NEEDED closure, init/property/sepolicy review, Jio IMS/VoLTE/5G device tests |
| Camera, audio, display, touch, fingerprint, sensors, connectivity HALs and overlays | REJECT donor hardware-specific pieces | Camellia HAL/provider availability, overlay target validation and exact-device functional tests |
| Framework Java/JAR/APEX and framework-res resources | PATCH-REQUIRED / candidate only | Package/API dependency closure, bootclasspath/APEX compatibility, hidden API checks, resource/overlay merge checks, framework boot test |
| SystemUI and control-center resources | PATCH-REQUIRED / candidate only | Framework class/resource closure, privileged permission review, signature/shared UID compatibility, SystemUI startup and status-bar tests |
| Settings app and settings provider resources | PATCH-REQUIRED / candidate only | Provider schema/API compatibility, permission and role checks, Settings launch and core settings regression tests |
| Launcher and non-privileged user apps | PORTABLE CANDIDATE only after screening | APK SDK/ABI, package manifest, signing lineage, required features, resource split and runtime dependency checks |
| Xiaomi service/framework extensions | PATCH-REQUIRED or REJECT per dependency | Identify exact MIUI framework classes/services, vendor API use, native libraries, signature permissions and service lifecycle |
| Fonts, sounds, wallpapers, static media | PORTABLE CANDIDATE | License/source provenance, resource references, density/format checks and storage budget |
| Priv-app permissions, default permissions, roles, overlays | PATCH-REQUIRED | Rebuild allowlists from actual packages; reject broad or unknown privileged grants; validate package names/signatures and overlay targets |
| SELinux policy, init rc, VINTF manifests/matrices | REJECT donor policy wholesale; patch camellia policy only | Never weaken enforcing policy to make donor services start; validate contexts, neverallows, service types, HAL instances and compatibility matrix |

## Mandatory rejection gates

1. Reject any donor native binary whose ELF machine/ABI does not match the camellia runtime or whose full dependency closure is missing.
2. Reject donor vendor API references that resolve only on beryl; do not stub hardware services or copy donor vendor libraries to silence link errors.
3. Reject zero-byte/corrupt APKs and packages with invalid manifests or unverifiable signing identity.
4. Reject package integration that needs an unreviewed shared UID, platform signature, privileged permission, bootclasspath change or SELinux allow rule.
5. Reject donor firmware, boot chain, partition metadata and radio stack regardless of matching Android API level.
6. Keep Android 16 base and donor extraction artifacts immutable; perform experiments on a separate integration workspace/branch.

## Integration sequence and exit criteria

1. Reconcile source inventory reports into a per-package/per-file ledger with source path, SHA-256, signer, ABI, required framework/vendor APIs, permissions and proposed disposition.
2. Resolve all 133 vendor API and 900 missing-native-dependency references into exact package/library owners. Resolve the 114 ABI mismatches and four zero-byte APKs individually.
3. Start with static media and isolated non-privileged apps; run APK parse, signer, ABI, dependency and permission checks.
4. Integrate one framework/UI subsystem at a time on a dedicated branch. Keep a revertible patch series and run static checks after every subsystem.
5. Only after framework and policy checks pass, attempt a clean Android 16 build. A successful build is not a boot test.
6. Produce image-size/partition-budget, AVB/signing, recovery/restore and checksum reports before any device test.
7. Test on a non-daily test device if possible. The exact India M2103K19I requires separate boot, RIL/IMS, Jio VoLTE/5G, Wi-Fi, Bluetooth, camera, audio, fingerprint, display, sensors, encryption, battery/thermal and OTA validation.

## Current execution truth

- Read-only ROM inspection is recorded complete in project history.
- This matrix is a new planning artifact only.
- No donor component is certified portable by this matrix.
- No merged ROM, flashable ZIP, successful Android build, or India-SKU device test is claimed.
- Do not flash the user's daily-use handset or relock its bootloader.
