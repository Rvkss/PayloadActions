# Run 89 — Inventory scope and empty-stub reconciliation

Date: 2026-12-12
Workflow run: 48917497607
Mode: static artifact consistency check

## Observed count differences

The artifact exposes several distinct scan scopes. They must not be conflated:

- Component path inventory: 9,082 target files and 6,518 donor files.
- Component category inventory: target/donor APK paths 112/209.
- APK metadata comparison: 159 target and 287 donor package records; reports complete scans and zero parse errors.
- APK signer audit: 159 target and 354 donor APK files; all 159 target and 354 donor signatures verified.

The target counts align for metadata and signer scans (159), while donor counts differ substantially (287 vs 354). The path-inventory donor APK count (209) is another separate scope. The current artifact does not include enough per-stage path manifests to reconcile every included/excluded path. Treat this as a report-scope discrepancy requiring instrumentation, not as evidence of missing or corrupt APKs.

## Empty entries

Component inventory includes:
- Target: 58 zero-byte entries.
- Donor: 46 zero-byte entries.
- Donor includes four zero-byte APK placeholder paths:
  - mi_ext/product/app/Calendar/Calendar.apk
  - mi_ext/product/app/messaging/messaging.apk
  - mi_ext/product/priv-app/Contacts/Contacts.apk
  - mi_ext/system_ext/app/MtkCalendar/MtkCalendar.apk

These four entries have the SHA-256 of an empty file. They are placeholders/empty entries in the extracted donor tree, not usable APK payloads. They should be excluded from APK candidate counts and should not be treated as APK corruption or as installable packages.

## Required tooling changes before relying on counts

1. Emit a canonical APK path manifest from each stage with path, partition, byte size, SHA-256, package name, and parser status.
2. Report zero-byte APK paths separately from valid APKs and parse failures.
3. Make metadata, signer, DEX and component inventory reports consume or cross-reference the same canonical APK path list where feasible.
4. Emit explicit counts for discovered paths, non-empty APKs, verified APKs, parsed package identities, duplicate package names, and skipped placeholders.
5. Add a reconciliation assertion/test: valid non-empty APK path set must be explainable across all audits, with every exclusion recorded.
6. Preserve distinct counts for APK variants/duplicate package names versus unique package IDs.

## Decision

No integration decision changes. All donor executable components remain review-only. The release gate stays closed; no flashable ZIP or binary merge is authorized.
