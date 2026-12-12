# HyperOS 3 camellia — Parallel engineering work plan

Updated: 2026-12-12
Branch: `hyperos3-camellia-port`

## Objective
Integrate selected HyperOS 3 user-facing components into the Android 16 LineageOS 23.2 camellia base without replacing camellia hardware support. This is a staged engineering plan, not a claim that integration or a build has completed.

## Parallel workstreams

| ID | Workstream | Current state |
|---|---|---|
| P1 | Target/donor/India stock extraction and inventories | DONE for the existing verified datasets; do not repeat extraction unless an input changes. |
| P2 | Overlay/resource audit | Static comparison DONE (47 target, 88 donor; 11 overlaps, none hash-identical). Resource/license/metadata/QA gate remains. No donor overlay approved. |
| P3 | APK/framework dependency graph | PARTIAL. First-wave blockers remain; exact missing-class to target provider mapping and signer/permission closure are not complete. No donor APK approved. |
| P4 | Native/ABI and hardware preservation | Static inventories DONE; 900 donor dependency names unresolved and 114 machine mismatches. Generated linker namespace, symbols and per-component closure remain. No donor hardware libraries. |
| P5 | India SKU/source provenance | Source-level India M2103K19I mapping and camelliain RSC alignment confirmed; 1,280/1,280 proprietary paths resolved. Eight regional firmware hash differences remain protected. Effective handset RSC/IMS/Jio tests NOT TESTED. |
| P6 | Feature selection/integration design | TRIAGE only. Wallpapers are the least-coupled candidate; license/metadata/resource QA still required. No donor component approved for direct copy. |
| P7 | Build/release engineering | BLOCKED pending focused dependency closure, integration, qualified host, reproducible build and release gates. |
| P8 | Exact-device validation | NOT TESTED; requires exact M2103K19I handset, restore readiness and Jio SIM validation. |

## Hard safety constraints
- Keep beryl boot, vendor, odm, vendor_boot, dtbo, modem, firmware, kernel, radio, camera, MediaTek HALs and other hardware-specific binaries out of camellia.
- Preserve camellia kernel/vendor/firmware/HALs and device overlays unless an individually justified, device-specific change is proven.
- No APK/JAR/overlay/native library is accepted based only on filename, package name, SDK level or successful parsing.
- No automatic copy/merge of donor components. Signer, API, dependency, permission, overlayable, SELinux and runtime checks are required.
- No flashable ZIP, phone flash or boot attempt until release checks and stock restore/recovery preparation are complete.

## Status refresh — Runs 36–41 (2026-12-12)

- **Run 36:** upstream libinit maps HWC=India + SKU=camellia to M2103K19I; camelliain RSC matches the captured India radio profile. Runtime RSC/Jio behavior NOT TESTED.
- **Run 37:** exact pinned kernel config comparison completed; retain camellian_gl_defconfig provisionally. No switch to India-EEA config without stock kernel/DTB evidence.
- **Run 38:** exact India product and vendor fingerprints separated; do not collapse them into one guessed fingerprint.
- **Run 39:** Android 16 build-property generation inspected; preserve partition-specific India vendor fingerprint/SPL and inspect generated per-partition properties after first qualified build.
- **Run 40:** device tree explicitly packages prebuilt camellia.dtb into boot.img and ships stock dtbo separately. Keep GL-derived config provisionally; exact India stock boot.img/DTB binary comparison remains.
- **Run 41 — DONE, source-sync only:** workflow 48930872100 completed successfully. It synced the 12 pinned projects: device/xiaomi/camellia, frameworks/base, frameworks/native, frameworks/opt/telephony, packages/services/Telephony, packages/apps/Settings, packages/apps/Launcher3, packages/modules/Connectivity, system/linkerconfig, system/core, system/sepolicy and bionic. Artifact 16598168029 was inspected and the report committed as RUN41_ANDROID16_API_LINKER_SOURCE_REVIEW_2026-12-12.md (commit 50d4747).
- Run 41 is a source ownership/input scan only. Its broad capped grep output is noisy and does not prove Xiaomi API presence/absence, APK compatibility, Binder service availability, signer/permission closure, generated linker namespace or ELF symbol compatibility. Do not treat workflow SUCCESS as a compatibility PASS.
- The exact 12 synced revisions are recorded in the Run 41 report. Reuse these pins; do not repeat source sync unless an input changes.
- Next focused work: recover exact missing-class descriptors from existing Run 93 results; map the five first-wave apps to exact Android 16 provider classes/JARs and Binder services; review manifest signer/shared UID/permissions and native dependencies. Keep all five blocked until closed.
- Continue separate India kernel/DTB evidence work only from existing verified stock artifacts; no repeated full firmware extraction. Keep ipsec_mon and its rc blocked pending direct IMS/ePDG dependency and generated linker/symbol closure.
- No full ROM integration, full build, flashable ZIP, flash, boot test or exact M2103K19I/Jio runtime PASS has occurred. No server has been rented and no spending has occurred.

## Build/release gates
A release requires selected-component dependency closure, signer/permission approval, overlay/resource validation, native dependency closure, compiled sepolicy/neverallow checks, generated linker configuration, reproducible full build, boot/partition/AVB checks, exact-device boot PASS and tested stock recovery/restore. A green audit workflow validates only its stated automation, not the ROM.
