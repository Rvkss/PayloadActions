# HyperOS 3 camellia — Parallel engineering work plan

Updated: 2026-12-12
Branch: `hyperos3-camellia-port`

## Objective
Integrate selected HyperOS 3 user-facing components into the Android 16 LineageOS 23.2 camellia base without replacing camellia hardware support. This is a staged engineering plan, not a claim that integration or a build has completed.

## Parallel workstreams

| ID | Workstream | Can run in parallel with | Required evidence / exit condition | Current state |
|---|---|---|---|---|
| P1 | Complete ROM extraction and inventory | P2, P3, P4 | Target and donor partition inventories plus checksums; extraction errors resolved | GitHub Runs 90–92 in progress at last check |
| P2 | Overlay manifest/resource audit | P1, P3, P4 | Package, targetPackage, targetName, isStatic, priority/category, resource IDs, overlayable policy, signer and partition recorded | Read-only bundle tooling added; manifest bundle pending |
| P3 | APK/framework dependency graph | P1, P2, P4 | Candidate APKs mapped to required framework classes/JAR providers, SDK, shared libs, permissions and signer | Initial Run 89 audit exists; detailed per-candidate work pending |
| P4 | Native/ABI and hardware preservation | P1, P2, P3 | Explicit blocklist for donor hardware stack; target provider/ABI/dependency map; no beryl device binaries admitted | Run 89 static ELF audit exists; runtime proof pending |
| P5 | Source pinning and India SKU provenance | P1–P4 | Exact target/device/kernel/modules/IMS revisions and India stock blob hashes pinned; unresolved provenance listed | Partial research exists; exact India source audit pending |
| P6 | Feature selection and integration design | P2, P3, P4 | Each feature has source, dependencies, target location, risk, rollback and test plan; only low-risk candidates progress | Not yet approved |
| P7 | Build/release engineering | P1–P6 | Reproducible build, image/partition/AVB/sepolicy/privapp/OTA checks; release gate passes | Blocked until evidence above is complete |
| P8 | Exact-device validation | P7 | M2103K19I hardware tests and Jio VoLTE/5G logs, all required cases PASS | Not started; requires user's phone |

## Hard safety constraints
- Keep beryl boot, vendor, odm, vendor_boot, dtbo, modem, firmware, kernel, radio, camera, MediaTek HALs and other hardware-specific binaries out of camellia.
- Preserve camellia kernel/vendor/firmware/HALs and device overlays unless an individually justified, device-specific change is proven.
- No APK/JAR/overlay/native library is accepted based only on filename, package name, SDK level or successful parsing.
- No automatic copy/merge of donor components. Signer, API, dependency, permission, overlayable, SELinux and runtime checks are required.
- No flashable ZIP, phone flash or boot attempt until release checks and stock restore/recovery preparation are complete.

## Near-term parallel batch
1. Finish the active extraction runs and use the newest successful artifact as the authoritative dataset.
2. Parse overlay manifest/resource metadata and triage donor overlays by target package and hardware sensitivity.
3. Extend per-APK dependency mapping from Run 89, prioritizing isolated non-privileged user-facing apps.
4. Pin source revisions and run India MIUI V14.0.6.0 blob provenance checks.
5. Produce a candidate feature matrix with explicit BLOCKED / REVIEW / ELIGIBLE_FOR_ISOLATED_TEST states.

## Status vocabulary
- **DONE**: output exists and was reviewed.
- **RUNNING**: a workflow or analysis is actually executing.
- **PENDING**: not yet performed.
- **BLOCKED**: cannot proceed until named prerequisite/evidence exists.
- **NOT TESTED**: requires the physical M2103K19I handset or Jio SIM.

A workflow being green means its stated automation succeeded; it does not prove ROM compatibility or device functionality.


## Release-gate hardening batch (2026-12-12)

- Hardened the automated release gate so it cannot pass on static extraction inventories or unverified device-test claims alone.
- Explicit gates now require selected-component review, framework/service dependency closure, signer/permission approval, overlay policy/resource validation, native dependency closure, reproducible build completion, exact-device boot PASS and tested recovery/stock restore.
- Unit tests prove that missing integration evidence and unresolved India blob paths remain BLOCKED. Only a complete explicit evidence fixture can produce PASS.
- CI Run 215 passed after the code and tests were both committed. This confirms audit-tool correctness, not ROM compatibility.
- Next parallel batch: inspect the India stock source for `ipsec_mon`, its init rc and mdota/ATCI files against the pinned camellia device tree; separately produce a minimal target-native feature shortlist that avoids donor framework dependencies. Exact handset/Jio tests and full Android source build remain externally blocked.


## India IMS/modem dependency audit workstream (2026-12-12)

- Added and tested the non-destructive India stock IMS/modem path audit. It checks IPsec monitor, MDOTA and ATCI candidate files and their init/SELinux references, compares candidate paths with the pinned proprietary blob list, and records hashes without copying binaries.
- Integrated the audit into the exact India MIUI V14.0.6.0.TKSINXM stock workflow. Run 31 is in progress; its output will establish which candidates actually exist in the India firmware and whether the target proprietary list includes them.
- Audit-tool tests pass in Run 220. No telephony file is approved for transplant; carrier configuration and modem diagnostic interfaces remain protected.
- In parallel, continue target-native feature triage and keep the full source build/device validation blocked until the appropriate build host and exact handset test window are available.
