# Run 41 — Android 16 API/provider and linker source-sync review
Date: 2026-12-12
Target: Redmi Note 10T 5G India M2103K19I / camellia
Branch: hyperos3-camellia-port
Workflow run: 48930872100 (run #3), SUCCESS
Artifact: 16598168029, camellia-android16-parallel-api-linker-review.zip
Artifact SHA-256: 4ed417e1b0873c793ad60699061be7fed53e1d1becd59c5a1b81c1504cd78b75
Report SHA-256: 33c08dd65cdbfa251a85bc7e0e3d484f3146d9915a02c7bfdb23fe1d087db401

## Result
The corrected workflow completed all stages successfully:
- Pinned target source sync completed.
- Source-level API/provider and linker input scan completed.
- Text report artifact uploaded and inspected.
- No proprietary or donor binary was copied; no ROM build or device operation occurred.

Exact synced revisions:
- device/xiaomi/camellia b66891910372565684035903164a1aadb916cd69
- frameworks/base 9267ac4a5fd7a2480466c486f956b5c1698b147d
- frameworks/native ac70bee677d41be737bfffb380a2a5b6e290324f
- frameworks/opt/telephony 748862e98ab585c5d1c879a6edec26ac50c5fe46
- packages/services/Telephony a64ac3b325a1b192644f56334c7da6f9c5c96582
- packages/apps/Settings 252409ee930c9f002fe63f7abc339cb61897e63a
- packages/apps/Launcher3 aea58dee681f5779668bb3e55f3acc25504186d4
- packages/modules/Connectivity c9f3e7795256bd4a3f99d02e604e24fd1552c2b3
- system/linkerconfig 12743643593c9f13784ed30424db2ea09a7bc65f
- system/core eb2de7321317226bbc1951382b3171fa59bb4d1d
- system/sepolicy 885cc500f6078a766d1f6def5ce4c06c55841773
- bionic ff9fe01e7e1e81febaf32b15fa561aec480a112c

## What the report establishes
- It records exact target source revisions and source ownership points for framework, Binder/service-manager, package permission/shared-library and linkerconfig investigation.
- The target tree's proprietary-files declarations include the MediaTek/vendor library paths previously reviewed in the India stock audit.
- Android 16 linkerconfig source reads system, system_ext, vendor and product linker configuration inputs and generates the runtime configuration from the selected product tree. The report does not contain a generated camellia product linker config.

## Important quality limitation
The workflow scan is intentionally broad and uses output caps (1,200 / 700 lines). The inspected output contains substantial false-positive noise from comments, test fixtures, generic Android service registrations and the general proprietary-files list. Therefore:
- The scan does NOT prove that the required Xiaomi/MIUI API hooks are present or absent.
- It does NOT map any of the five donor APKs to exact target provider JARs, Binder services, permissions or signer policy.
- It does NOT prove any donor app is binary-compatible.
- It does NOT generate /linkerconfig/ld.config.txt or resolve ELF symbol/version dependencies.
The workflow's SUCCESS means source sync and report generation succeeded, not that compatibility passed.

## Decision / next work
1. Treat the 12-project source sync as complete and reusable at the exact revisions above; do not repeat it unless a pinned input changes.
2. Replace broad grep triage with a focused class/API ownership map using the exact missing-class descriptors from the existing Run 93 APK audit for Sound Recorder, Theme Manager, File Explorer, Gallery and WallpaperOS3.
3. Match each candidate's manifest declarations, signer/shared UID, privileged permissions, Binder services and native dependencies before any copy decision.
4. For ipsec_mon, keep the daemon and rc blocked until generated linker namespace/symbol closure and direct IMS/ePDG dependency are proven.
5. Keep donor hardware libraries, kernel, vendor, modem, firmware and overlays excluded.
6. Full product build, generated linker config, compiled sepolicy/neverallow, boot image validation and exact M2103K19I/Jio tests remain future gates.

Status: source sync DONE; focused compatibility closure PARTIAL; ROM integration NOT DONE; compile/ZIP/flash NOT DONE; exact India handset/Jio runtime validation NOT TESTED.
