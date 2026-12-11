# APK signer certificate audit

The apk_signer_audit.py tool runs Android apksigner verify --verbose --print-certs against every APK path in target and donor static metadata reports. It records certificate SHA-256 digests and verified v1/v2/v3 schemes, then compares certificate digests for matching package variants.

A certificate match is only static evidence. It does not prove signing lineage, platform-key trust, shared UID eligibility, privileged permission eligibility or runtime compatibility. Failed verification and missing APK paths are retained as explicit failures. No APK is copied or installed.

The full ROM extraction workflow installs apksigner, runs the tool after APK metadata extraction, and uploads apk-signer-audit.json alongside the other audit reports.
