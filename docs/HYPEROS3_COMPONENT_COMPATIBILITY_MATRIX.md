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


## Reconciled source-level evidence from the existing camellia work area

The existing `hyperos3-camellia-port` branch already contains a more detailed compatibility matrix and inventory tools. This section incorporates that evidence; it does not repeat ROM extraction.

### Android 16 base pin and India SKU blockers

- Pinned base release: `lineage-23.2-20261208-UNOFFICIAL-camellia.zip`, expected SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`.
- Pinned source manifest is commit-pinned: device tree `b66891910372565684035903164a1aadb916cd69`, kernel `2c7bbf580bee5d0848cb8a9f29110ca629533d99`, connectivity modules `edb6d7d434f6ba43f669c1efedcc64d79312ecb9`, plus pinned MediaTek/Xiaomi hardware, vendor sepolicy and IMS repositories.
- The upstream tree's blobs are Global-derived from `V14.0.6.0.TKSMIXM`, while the user's handset is `V14.0.6.0.TKSINXM`. The existing audit reports all 1,280 proprietary source paths resolve but eight connectivity firmware hashes differ between India stock and Global-derived pins. Keep the India firmware bytes; do not substitute Global or beryl files. Resolve those eight hashes and their exact paths before packaging.
- Upstream device tree supports the M2103K19I model in its SKU list, but the maintainer tests only M2103K19C; India SKU remains untested. Do not treat the M2103K19C report as validation for this phone.
- The upstream product tree currently carries M2103K19C model identity and Global-derived fingerprint/build description. Do not blindly rewrite these: derive correct model/build identity from exact India stock properties and bootloader SKU, then validate OTA, CTS/Play Integrity implications.
- The selected 4 GB Dalvik/heap profile patch is recorded as prepared but not applied to a fully synced tree or runtime-tested. Apply only after reviewing the exact patch and test memory pressure, LMKD, zRAM, idle drain and thermal behavior.
- The current device kernel is 4.14.357-openela. The 2026-12-08 release backports Linux 5.10 BPF functionality so Android 16 networking features can run without broad userspace workarounds. Keep this camellia kernel; do not replace it with beryl kernel.

### Existing donor/base inventory findings — run 82 record

The existing branch matrix reports the following static scan results. These are triage evidence, not component approvals:

| Package / group | Missing target framework classes |
|---|---:|
| Sound Recorder | 9 |
| Theme Manager | 23 |
| File Explorer | 20 |
| Gallery | 37 |
| WallpaperOS3 | 19 |
| Settings | 90 |
| SystemUI | 80 |
| HyperOS launcher | 53 |
| SystemUI plugin | 37 |
| Camera | 126 |
| Security Center | 97 |

- The scan reports 146 donor framework JARs versus 45 target JARs.
- 133 donor APKs reference Xiaomi/MIUI-specific types.
- 900 unresolved donor native-library dependency records and 114 machine/ABI mismatch records were reported. APK-embedded native libraries are included; APEX, linker namespaces, VNDK and symbol-version resolution were not complete.
- Gallery has unresolved `libmialgo_utils.so` and `libxmi_slow_motion_mein.so` dependencies. Similar-looking libraries in another APK are not valid substitutes.
- Duplicate Settings/SystemUI copies in system and system_ext must not be double-counted.
- First-wave apps remain review-only; Settings, SystemUI, launcher, Camera and Security Center remain blocked for direct replacement.

### Donor archive identity — keep the two workflows distinct

- The source work area's read-only input audit expects the **beryl fastboot TGZ** `beryl_in_global_images_OS3.0.303.0.WOQINXM_20261020.0000.00_16.0_in_d01576a00f.tgz`, MD5 `d01576a00fce56df137f5bb6e24a164f`.
- The separate GitHub Actions OTA inspection workflow pins the **beryl recovery OTA ZIP** `beryl_in_global-ota_full-OS3.0.303.0.WOQINXM-user-16.0-ec2e1f86e6.zip`, MD5 `ec2e1f86e6513e25a040d09e48f88f8f`; it extracts only system/system_ext/product for comparison.
- These are two different archives with different checksums and extraction purposes. Never pass the OTA ZIP to the fastboot-TGZ audit script or claim their checksums are interchangeable.

### Build-host gate

The existing project matrix records an Actions runner measurement of 15 GiB RAM and 86 GiB free disk, against a project build gate of 64 GiB RAM and 400 GiB free disk. Do not attempt a full Android source build on that undersized runner; use a suitably provisioned build host or a deliberately scoped incremental compile for an independently testable module.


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
