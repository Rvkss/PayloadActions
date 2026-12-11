# Run 25 — Android 16 / HyperOS 3 extraction findings

Date: 2026-12-11
Workflow: https://github.com/Rvkss/PayloadActions/actions/runs/48773579071
Target: LineageOS 23.2 Android 16, camellia, release 23.2-20261208
Donor: HyperOS 3 Android 16, beryl, OS3.0.303.0.WOQINXM

## Integrity and extraction

- Target archive SHA-256: `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af` (verified).
- Donor fastboot archive MD5: `d01576a00fce56df137f5bb6e24a164f` (verified).
- Target payload and donor super partitions were extracted read-only.
- Donor super contains product_a, system_a, system_ext_a, vendor_a, odm_dlkm_a, system_dlkm_a, vendor_dlkm_a and mi_ext_a.
- Donor vendor/system hardware partitions remain prohibited from transplant.

## Inventory summary

| Category | Camellia target | HyperOS donor |
|---|---:|---:|
| APK files | 112 | 270 |
| Framework JARs | 45 | 146 |
| Overlays | 47 | 88 |
| Permission XML | 116 | 110 |
| Native libraries | 2,356 | 1,908 |
| Init configuration files | 165 | 112 |
| All inventoried files | 9,082 | 6,518 |

The relative-path triage identified 200 donor-only APK paths, 70 donor-only framework JAR paths, 77 donor-only overlays, 57 donor-only permission XML paths, 910 donor-only native-library paths and 56 donor-only init-configuration paths. These are *review queue counts*, not safe-to-copy counts.

## APK scan limitations

- Target APK static scan saw 159 package entries, zero parser errors, 103 partial metadata records; scan completeness is false.
- Donor APK static scan saw 358 APK paths, parsed 296 entries, had 62 parser errors and 39 partial metadata records; scan completeness is false.
- The package comparison lists donor-only packages, but this does not establish that they are compatible or even independently installable.
- APK package metadata does not establish signature compatibility, shared UID compatibility, framework API availability, native ABI compatibility, SELinux policy, privileged permission allowlists or runtime behavior.

## Decision

No APK, framework JAR, overlay, native library, permission XML or init script is automatically approved for merge. The next pipeline stage emits a conservative candidate-policy report with explicit review decisions. No flashable ZIP is authorized by this static audit.

The India SKU remains a release blocker: the user's handset is M2103K19I on MIUI V14.0.6.0.TKSINXM; the upstream Android 16 target tree reports M2103K19I untested and its published blob source is Global. Exact India firmware/vendor comparison and real-device Jio VoLTE/5G testing remain mandatory.
