# HyperOS 3 camellia — Parallel engineering work plan

Updated: 2026-12-12
Branch: hyperos3-camellia-port

## Objective
Integrate selected HyperOS 3 user-facing components into the Android 16 LineageOS 23.2 camellia base without replacing camellia hardware support. This is a staged engineering plan, not a claim that integration or a build has completed.

## Parallel workstreams

| ID | Workstream | Current state |
|---|---|---|
| P1 | Target/donor/India stock extraction and inventories | DONE for the existing verified datasets; do not repeat extraction unless an input changes. |
| P2 | Overlay/resource audit | Static comparison DONE (47 target, 88 donor; 11 overlaps, none hash-identical). Resource/license/metadata/QA gate remains. No donor overlay approved. |
| P3 | APK/framework dependency graph | PARTIAL. Run 42 focused triage confirms all five first-wave apps have missing Xiaomi framework classes; no donor APK approved. |
| P4 | Native/ABI and hardware preservation | Static inventories DONE; 900 donor dependency names unresolved and 114 machine mismatches. Generated linker namespace, symbols and per-component closure remain. No donor hardware libraries. |
| P5 | India SKU/source provenance | Source-level India M2103K19I mapping and camelliain RSC alignment confirmed; 1,280/1,280 proprietary paths resolved. Eight regional firmware hash differences remain protected. Effective handset RSC/IMS/Jio tests NOT TESTED. |
| P6 | Feature selection/integration design | TRIAGE only. Static wallpapers remain the least-coupled candidate; license/metadata/format/resource QA still required. No donor component approved for direct copy. |
| P7 | Build/release engineering | BLOCKED pending focused dependency closure, integration, qualified host, reproducible build and release gates. |
| P8 | Exact-device validation | NOT TESTED; requires exact M2103K19I handset, restore readiness and Jio SIM validation. |

## Hard safety constraints
- Keep beryl boot, vendor, odm, vendor_boot, dtbo, modem, firmware, kernel, radio, camera, MediaTek HALs and other hardware-specific binaries out of camellia.
- Preserve camellia kernel/vendor/firmware/HALs and device overlays unless an individually justified, device-specific change is proven.
- No APK/JAR/overlay/native library is accepted based only on filename, package name, SDK level or successful parsing.
- No automatic copy/merge of donor components. Signer, API, dependency, permission, overlayable, SELinux and runtime checks are required.
- No flashable ZIP, phone flash or boot attempt until release checks and stock restore/recovery preparation are complete.

## Status refresh — Runs 36–42 (2026-12-12)

- **Run 36:** upstream libinit maps HWC=India + SKU=camellia to M2103K19I; camelliain RSC matches the captured India radio profile. Runtime RSC/Jio behavior NOT TESTED.
- **Run 37:** exact pinned kernel config comparison completed; retain camellian_gl_defconfig provisionally. No switch to India-EEA config without stock kernel/DTB evidence.
- **Run 38:** exact India product and vendor fingerprints separated; do not collapse them into one guessed fingerprint.
- **Run 39:** Android 16 build-property generation inspected; preserve partition-specific India vendor fingerprint/SPL and inspect generated per-partition properties after first qualified build.
- **Run 40:** device tree explicitly packages prebuilt camellia.dtb into boot.img and ships stock dtbo separately. Keep GL-derived config provisionally; exact India stock boot.img/DTB binary comparison remains.
- **Run 41 — DONE, source-sync only:** workflow 48930872100 completed successfully and synced 12 pinned Android 16 projects. Artifact 16598168029 was inspected; report RUN41_ANDROID16_API_LINKER_SOURCE_REVIEW_2026-12-12.md committed. Reuse the pinned source revisions; do not repeat source sync unless inputs change.
- **Run 41 limitation:** broad capped grep output is noisy and does not prove Xiaomi API presence/absence, APK compatibility, Binder service availability, signer/permission closure, generated linker namespace or ELF symbol compatibility.
- **Run 42 — DONE, existing-data triage only:** reused Run 93 artifact 16593696211 (SHA-256 6c33e2dc07db9e9da0e76aba8d9693d737efeaab9b13abd4860fb880d0f33e78); no extraction repeated. All five first-wave apps are donor-only packages and depend on Xiaomi framework types missing from the target framework: Sound Recorder 9, Theme Manager 23, File Explorer 20, Gallery 37, WallpaperOS3 19. Gallery also has two unresolved native dependencies (libmialgo_utils.so and libxmi_slow_motion_mein.so). Other four show no missing direct DT_NEEDED dependency in the static scan, which is not runtime proof. Details and hashes are in RUN42_FIRST_WAVE_APK_DEPENDENCY_TRIAGE_2026-12-12.md (commit d44b2d5).
- The signer audit found zero certificate matches across 43 overlapping package variants; the five candidates themselves are donor-only, so that comparison is not a direct signer comparison for them. Permission audit has parser/coverage limitations and must not be treated as a final allow/deny list.
- **Decision:** no first-wave APK is approved. Keep Gallery lowest priority; Sound Recorder is the smallest API gap but remains blocked. Prefer static wallpaper/media assets only after license, format, metadata and resource QA.
- Next work: inspect candidate-specific exact class descriptors and identify any target-side implementation/provider alternatives; independently review static wallpaper assets for format/resource metadata/licensing. Keep all donor framework JARs and donor hardware binaries excluded. Keep ipsec_mon and its rc blocked pending direct IMS/ePDG dependency and generated linker/symbol closure.
- **Run 43 — DONE, static wallpaper QA only:** reused Run 93's existing resource bundle. 87 wallpaper image paths decoded successfully (80 JPEG, 7 RGBA PNG); 63 unique SHA-256 values across the 87 paths, 15 duplicate groups, 33 mask files, ~80.8 MiB. No wallpaper catalogue/license metadata was present. Static wallpaper files remain HOLD pending redistribution provenance and target picker/resource integration; masks/dynamic groups excluded. Report `RUN43_STATIC_WALLPAPER_RESOURCE_QA_2026-12-12.md` committed (corrected report commit `8572fa0`). No image copied into the ROM.
- **Run 44 — DONE, existing manifest metadata only:** reused Run 93 metadata; no APK extraction/source sync repeated. Five donor-only apps request 53–85 permissions each, include 11–43 Xiaomi/MIUI namespace permissions, and expose 13–106 manifest components. Sound Recorder has high-impact audio/cross-user/phone-state permission requests; Gallery has broadest surface (85 permissions, 212 components, 106 exported) and remains lowest priority. WallpaperOS3 requests MANAGE_APP_TOKENS and cross-user access. No target grants, allowlists, signer identity or SELinux domain inferred; no permission XML/app copied. Report `RUN44_FIRST_WAVE_MANIFEST_PERMISSION_RISK_2026-12-12.md` (commit 7dda0e9).
- **Run 45 — DONE, exact missing-class family map:** reused Run 93 DEX descriptors; no re-extraction. Grouped the five apps' missing APIs into MiMotion, MIUI Build/FeatureParser/Haptic, theme resource/icon, cross-user/account/backup and Binder service families. Sound Recorder has the smallest API gap but depends on MIUI audio playback/backup/account and powerful permissions; no APK is integration-approved. Do not add empty Binder stubs or transplant donor framework JARs. Report `RUN45_MISSING_CLASS_FAMILY_MAP_2026-12-12.md` (commit 306a0b9).
- **Run 46 — DONE, target-native fallback inventory:** reused Run 93 package/component metadata. Target already includes LineageOS Recorder (`org.lineageos.recorder`, Android 16), Gallery2, DocumentsUI, Wallpaper picker and ThemePicker. Keep these as baseline providers while donor Sound Recorder/Gallery/File Explorer/WallpaperOS3/Theme Manager remain blocked. DocumentsUI is only SAF/document browsing, not a full file manager. Gallery2/ThemePicker metadata needs aapt2 reparse due resource warnings. No donor APK/resource copied. Report `RUN46_TARGET_NATIVE_FALLBACK_APP_INVENTORY_2026-12-12.md` (commit bd55e54).
- **Run 48 — DONE, target-native provider manifest baseline:** reused Run 93 target/donor metadata. Target Recorder 9 permissions/7 components/2 exported; Gallery2 21/36/4; DocumentsUI 19/17/11; ThemePicker 22/13/6; ThemesStub 0/0/0. Donor candidates have much broader surfaces: Sound Recorder 61/67/37, Gallery 85/212/106, File Explorer 76/102/37, WallpaperOS3 53/16/13. Keep target providers; DocumentsUI is SAF only and ThemesStub is not a full theme engine. Report `RUN48_TARGET_NATIVE_PROVIDER_MANIFEST_BASELINE_2026-12-12.md` (commit 8b1551d).
- **Run 47 — DONE, donor overlay target-package triage:** reused Run 93 overlay/target package metadata. Donor overlays aimed at absent Xiaomi packages (miwallpaper, miui.rom, miui.system, securitycore, thememanager, etc.) are direct-transplant rejects. Overlays targeting common Android/Settings/SystemUI/Phone packages remain unapproved until exact resource/overlayable/RRO/signing/SELinux validation. No donor overlay copied. Report `RUN47_DONOR_OVERLAY_TARGET_PACKAGE_TRIAGE_2026-12-12.md` (commit dfc4193).
- Next focused work: exact-class provider ownership and package-specific permissions/signing for any app candidate; do not re-run broad source sync. For wallpapers, resolve license/provenance before inclusion. Keep India stock boot/DTB binary comparison pending an existing exact stock boot artifact; do not re-extract full firmware.
- No full ROM integration, full build, flashable ZIP, flash, boot test or exact M2103K19I/Jio runtime PASS has occurred. No server has been rented and no spending has occurred.

## Build/release gates
A release requires selected-component dependency closure, signer/permission approval, overlay/resource validation, native dependency closure, compiled sepolicy/neverallow checks, generated linker configuration, reproducible full build, boot/partition/AVB checks, exact-device boot PASS and tested stock recovery/restore. A green audit workflow validates only its stated automation, not the ROM.
