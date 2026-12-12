# HyperOS 3 parallel triage — 2026-12-12

Target: Redmi Note 10T 5G India (camellia / M2103K19I), LineageOS 23.2 Android 16.
Donor: Redmi Note 14 5G (beryl), HyperOS 3 Android 16, OS3.0.303.0.WOQINXM (Global donor image).

This is a static compatibility decision record based on the recovered extraction inventory and partial source integration report. It does not authorize copying binaries or produce a flashable build.

## 1. Framework/API dependency mapping

- Target framework JAR inventory: 45; donor framework JAR inventory: 146.
- Donor framework class definitions: 29,196; donor MIUI/vendor class inventory: 7,215.
- 133 donor APKs reference Xiaomi/MIUI vendor types.
- Framework DEX scan errors: 0 on both target and donor framework scans; this is static type-reference evidence, not runtime proof.
- High-risk missing API examples:
  - Gallery: 37 donor framework classes absent from target, including MiShare Binder APIs.
  - Theme Manager: 23 absent classes, including ThemeResources, ThemeNativeUtils, IconCustomizer, and MIUI backup/DRM APIs.
  - File Explorer: 20 absent classes, including MirrorManager and MIUI theme/account APIs.
  - WallpaperOS3: 19 absent classes, including MiMotion Binder APIs and MIUI theme/backup APIs.
  - Sound Recorder: 9 absent classes, including MiuiAudioPlaybackRecorder, FeatureParser, MIUI backup/account APIs.
- Donor native scan: 2,800 shared objects; 900 have dependencies not found in target; 114 machine/ABI mismatches were flagged. A further 853 donor libraries were classified by device-critical names. The scan does not fully resolve linker namespaces, VNDK/APEX visibility, symbol versions, or runtime loading.
- Decision: do not transplant donor framework JARs or native libraries as a batch. Build a per-component provider/dependency graph first. Preserve target Android 16 core framework and all camellia hardware/vendor interfaces.

## 2. India SKU and firmware identity

- User-confirmed handset identity: M2103K19I, India MIUI 14 V14.0.6.0.TKSINXM.
- Recovered partial source report confirms init SKU mapping for India M2103K19I and the camelliain RSC configuration path.
- The current upstream device product defaults still declare PRODUCT_MODEL M2103K19C and Global fingerprint V14.0.6.0.TKSMIXM. These defaults must not be accepted unchanged for an India release.
- The donor image is Global beryl WOQINXM and is not a source of camellia modem, firmware, vendor, ODM, kernel, camera, or radio components.
- Decision: keep all India handset firmware/vendor blobs and radio stack from the camellia target baseline. Before changing build identity, inspect the exact India firmware's build properties and SKU/HWC selection on the handset. Do not fabricate a fingerprint or infer it from the donor.
- Remaining hard gate: exact current India stock property capture and hash-level comparison of the target's India proprietary blobs. The available extraction inventory does not contain the user's live handset properties.

## 3. HyperOS component selection

### Static review only — not yet approved for copying
The five APKs ranked in the inventory's first-wave static review queue are:
- Sound Recorder (9 missing MIUI framework classes)
- Theme Manager (23)
- File Explorer (20)
- Gallery (37)
- WallpaperOS3 (19)

All five still have substantial MIUI API/permission dependencies. The permission audit contains 8,306 permission requests across 354 APKs and 5,782 references not defined by the target permission inventory. No APK is automatically safe to install as a privileged/system app. The policy explicitly sets automatic_copy_allowed=false and flashable_zip_allowed=false.

### Safest initial feature layer
Prioritize resource-only content from the donor product media/theme trees, after archive integrity, licensing, dimensions, and path checks:
- static wallpapers and lockscreen images/previews;
- ringtones, alarms, notification and UI sounds;
- theme preview images and other non-executable visual assets.

Keep these as optional user-selectable resources initially. Do not import Theme Manager, launcher, SystemUI, Settings, permission XML, overlays, init rc files, or native libraries as part of this low-risk resource pass. Theme package formats (.mrc/.mrm) remain parser/format-dependent and are not approved merely because they are data files.

### Blocked pending device-specific dependency work
- Camera, InCallUI, MMS/Phone/Telephony overlays, SystemUI/Settings overlays, fingerprint/ATCI services and other device-critical packages.
- HyperOS launcher, Theme Manager, Gallery and other apps with unresolved framework APIs.
- Any donor hardware partition or device-specific binary.

## Current disposition

- Completed: static dependency triage, India-vs-Global identity discrepancy identified, first safe resource-only feature tier selected.
- Not completed: India handset property capture, exact India blob hash validation, donor resource extraction/format validation, framework shims/provider implementations, app integration, full source sync, ROM compile, boot/Jio 5G/VoLTE tests.
- No flashable ZIP has been created. Do not flash anything based on this report.

## Next execution order

1. Extract and validate only static media assets into a separate optional resource package; do not touch system partitions.
2. Resolve India product identity from the exact camellia India stock build and correct product defaults in a separate patch.
3. Generate per-APK class/provider and permission matrices for the five static-review candidates; only then choose one isolated app for a disposable build experiment.
4. Keep all hardware-critical components from camellia and run compile/boot/network/camera tests before any release claim.


### Candidate permission matrix (static)

| Candidate | Permission requests | Not defined in target permission inventory | Missing MIUI framework classes |
|---|---:|---:|---:|
| Sound Recorder | 61 | 44 | 9 |
| Theme Manager | 72 | 53 | 23 |
| File Explorer | 76 | 60 | 20 |
| Gallery | 85 | 75 | 37 |
| WallpaperOS3 | 53 | 40 | 19 |

These undefined-permission counts are static inventory differences, not proof that every permission is required at runtime. They do show why simply copying an APK and granting broad privileged permissions would be unsafe. The first-wave order is a review queue, not a safety ranking.
