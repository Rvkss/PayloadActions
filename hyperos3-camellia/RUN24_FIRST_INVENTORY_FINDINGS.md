# Run 24 — first target / HyperOS 3 donor inventory findings

Date: 2026-12-11  
Workflow run: https://github.com/Rvkss/PayloadActions/actions/runs/48772118144  
Artifact: `camellia-rom-extraction-inventory` (artifact ID `16516444747`)  
Artifact SHA-256: `949ff2a9945e8831ab5eaa6e6e20ffbdc76b3f6b8f44c0ecd9125833b703cd1d`

## What completed

The GitHub Actions job completed successfully. It verified and extracted:
- Target: LineageOS 23.2 Android 16 camellia ZIP, SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`.
- Donor: India HyperOS 3 beryl OS3.0.303.0.WOQINXM fastboot archive, MD5 `d01576a00fce56df137f5bb6e24a164f`.
- Both target payload filesystems and donor logical partitions were extracted for read-only inspection.
- All four APK parser/comparator unit tests passed.
- Component inventories, path/hash triage, raw aapt metadata and partial static APK reports were uploaded.

This is an inventory/audit success, not a ROM build, compatibility certification or device test.

## Donor super layout

The beryl `super.img` contains eight logical partitions:
- `product_a`: 3.1 GB
- `system_a`: 928.9 MB
- `system_ext_a`: 961.3 MB
- `vendor_a`: 2.1 GB
- `mi_ext_a`: 574.1 MB
- `vendor_dlkm_a`: 15.4 MB
- `system_dlkm_a`: 7.7 MB
- `odm_dlkm_a`: 340 KB

This is the donor's layout only. It must not be used as camellia's target partition map or installer sizing.

## First-pass file counts

| Category | Camellia target | Beryl donor | Donor-only paths | Same path, different hash |
|---|---:|---:|---:|---:|
| APK files | 159 | 310 | 290 | 19 |
| Framework JARs | 45 | 76 | 71 | 5 |
| Permission XML | 115 | 146 | 117 | 8 |
| Native libraries | 2,347 | 6,046 | 5,386 | 657 |
| Init RC/config files | 165 | 214 | 179 | 14 |

Important inventory caveat: overlay APKs were classified as generic APKs because the inventory classifier checks the `.apk` extension before the overlay path. The overlay category therefore shows zero even though overlay APKs are present. Fix the classifier and rerun the inventory before making overlay-specific decisions.

Counts are path/hash inventory counts, not dependency or compatibility results. The donor-only path list includes many components unrelated to the intended visual feature port.

## APK metadata scan is incomplete

- Target: 159 APK paths; 56 fully parsed records; 103 aapt errors.
- Donor: 310 APK paths; 247 fully parsed records; 63 aapt errors.
- The comparison currently has only 2 matched package names: `com.android.carrierconfig` and `com.mediatek.ims`. Because both scans are incomplete, this is not a meaningful estimate of total package overlap.
- Many failures show aapt resource-table or manifest-attribute decoding errors, including output where package/SDK/permission lines were emitted before aapt returned failure. The current parser discards those partial lines. Some donor `mi_ext` APK paths are reported as invalid/non-standalone APK archives and need separate inspection.
- The present tool uses the Ubuntu `aapt` binary. Re-run with a current Android 16-capable `aapt2` (or a second independent manifest parser) and retain partial output with explicit confidence flags. Do not label the current parse errors as corrupted ROM APKs.

## Important matched package: MediaTek IMS

The only currently matched Xiaomi/MediaTek-critical package is `com.mediatek.ims`:
- Target package version: 33 / version name 13 / min SDK 33 / target SDK 33.
- Donor package version: 36 / version name 16 / min SDK 36 / target SDK 36.
- The donor manifest requests `CAPTURE_VIDEO_OUTPUT` and `com.mediatek.permission.READ_CALL_TYPE` not listed in the target metadata; target lists several permissions absent from donor metadata.

This is not approval to replace the target IMS. Beryl uses a different SoC/platform and its IMS stack is coupled to its modem, RIL, framework extensions, carrier configuration and privileged permissions. Preserve the pinned camellia MediaTek IMS package and India-stock modem/vendor dependencies. Jio VoLTE must be tested on the exact M2103K19I.

## Integration decisions from this inventory

1. **Do not transplant** donor kernel, boot, vendor, odm, vendor_dlkm, system_dlkm, modem, firmware, radio, camera or hardware HALs. The donor is beryl/MT6855-class hardware while camellia is MT6833; matching Android 16 does not make hardware interfaces interchangeable.
2. Do not transplant donor framework JARs or `miui-services` / `miui-framework` / HyperOS telephony jars wholesale. The inventory shows a large framework surface absent from the target; there is no API, service, signature, sepolicy or runtime proof.
3. Do not replace camellia IMS, CarrierConfig or telephony stack based on the two incomplete package matches.
4. First low-risk candidates remain non-executable assets (wallpapers, fonts, sounds, icons and boot animation), subject to licensing, format and resource checks.
5. Next candidate tier: individual user-facing apps only after full package identity, signing, shared libraries, SDK, privileged permissions, framework API calls, native ABI, SELinux and runtime checks.
6. Overlays remain candidates only after correcting inventory classification and comparing target resources, overlayable declarations, OverlayConfig policy and signature/install requirements.
7. Keep Settings, SystemUI, Control Center, Security Center, power/performance and framework services in the high-risk/research-only tier until dependency closure is demonstrated.

## Required next engineering tasks

- Correct overlay classification so overlay APK paths are separately reported while still included in total APK counts.
- Update APK scanner to use a current `aapt2` and preserve partial `badging` / permissions output when tools emit useful metadata but exit non-zero.
- Add a second independent parser for manifest package/version/SDK/permissions if feasible; compare its results with aapt2.
- Inspect the four donor `mi_ext` APK paths that aapt reports as invalid and verify whether they are real APKs, symlinks/placeholders or extraction artifacts.
- Generate a candidate shortlist only after the corrected complete scan. Then inspect each candidate's signing cert, shared UID, privileged allowlist, required shared libraries, native dependencies, framework API and SELinux needs.
- Continue India SKU identity and stock vendor/modem/firmware audit in parallel.

## Limitations

The artifact does not contain the source archives or extracted full filesystems; it contains inventories and metadata reports. No donor APK has been installed, no image has been modified, no Android source build has run, and no ROM has been flashed or tested on the user's phone.